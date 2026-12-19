"""Offline, read-only preflight for generated Transitional Word documents."""
from __future__ import annotations

import io
import re
import stat
import zipfile
import zlib
from pathlib import Path
from xml.parsers import expat

__version__ = "1.0.1"
LIMIT = 2_900_000
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main|"
GUIDE = "https://kinetik-agents.netlify.app/word-pilot"
# Relative order of selected OOXML properties, not a complete schema validator.
ORDER = {
    "tbl": "tblPr tblGrid tr".split(),
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription tblPrChange".split(),
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark headers cellIns cellDel cellMerge tcPrChange".split(),
    "tblBorders": "top start left bottom end right insideH insideV".split(),
    "tcBorders": "top start left bottom end right insideH insideV tl2br tr2bl".split(),
}
PART = re.compile(r"word/(?:document|header[0-9]*|footer[0-9]*|footnotes)\.xml")


def _stop(*_):
    raise ValueError()


def _metadata(payload, part, budget):
    """Reject active relationships and unsupported document types before review."""
    parser = expat.ParserCreate(namespace_separator="|")
    parser.StartDoctypeDeclHandler = parser.EntityDeclHandler = _stop
    parser.ExternalEntityRefHandler = _stop
    base = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties|HyperlinkBase"
    rel = "http://schemas.openxmlformats.org/package/2006/relationships|Relationship"
    main = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
    stack = []
    main_types = []

    def enter(tag, attrs):
        budget[0] -= 1
        if budget[0] < 0 or len(stack) >= 64 or len(attrs) > 128 or (stack and stack[-1] == base):
            _stop()
        if tag.split("|")[-1] == "HyperlinkBase" and (tag != base or attrs):
            _stop()
        if part.endswith(".rels") and tag.split("|")[-1] == "Relationship":
            target = attrs.get("Target", "")
            if (tag != rel or attrs.get("TargetMode", "Internal") != "Internal" or not target
                    or ":" in target or target.startswith("//") or "\\" in target):
                _stop()
        if part == "[Content_Types].xml":
            content = attrs.get("ContentType", "")
            if "macroenabled" in content.lower() or "vbaproject" in content.lower():
                _stop()
            if attrs.get("PartName") == "/word/document.xml":
                main_types.append(content)
        stack.append(tag)

    def inside(*_):
        if stack and stack[-1] == base:
            _stop()

    parser.StartElementHandler = enter
    parser.EndElementHandler = lambda _: stack.pop()
    parser.CharacterDataHandler = parser.CommentHandler = inside
    parser.ProcessingInstructionHandler = parser.StartCdataSectionHandler = inside
    parser.Parse(payload, True)
    if part == "[Content_Types].xml" and main_types != [main]:
        _stop()


class _AmbiguousBreaks(ValueError):
    pass


def _parse(payload, part, counts, budget, notes, references):
    parser = expat.ParserCreate(namespace_separator="|")
    parser.StartDoctypeDeclHandler = parser.EntityDeclHandler = _stop
    parser.ExternalEntityRefHandler = _stop
    stack = []
    roots = {"word/document.xml": "document", "word/footnotes.xml": "footnotes"}
    root = roots.get(part, "hdr" if part.startswith("word/header") else "ftr")
    body = False
    paragraphs = []

    def record(kind):
        if not paragraphs:
            return
        if kind and paragraphs[-1] and kind != paragraphs[-1]:
            raise _AmbiguousBreaks()
        paragraphs[-1] = kind

    def start(tag, attrs):
        nonlocal body
        budget[0] -= 1
        if budget[0] < 0 or len(stack) >= 64 or len(attrs) > 128:
            _stop()
        name = tag[len(W):] if tag.startswith(W) else None
        if not stack and name != root:
            _stop()
        if name in {"altChunk", "object", "control", "fldSimple", "fldChar", "instrText"}:
            _stop()
        if name == "body" and len(stack) == 1:
            body = True
        if name in {"br", "t", "footnoteRef"} and (not stack or stack[-1][0] != "r"):
            _stop()
        if name == "p":
            paragraphs.append(None)
        if stack and stack[-1][0] == "r" and name not in {"rPr", "t"}:
            record("explicit" if name == "br" and attrs.get(W+"type", "textWrapping") == "textWrapping" else None)
        if name == "footnoteReference":
            references.add(attrs.get(W + "id"))
        if name == "footnote" and attrs.get(W + "type", "normal") == "normal":
            number = attrs.get(W + "id")
            if not number or number in notes:
                _stop()
            notes.add(number)
        if stack and stack[-1][0] in ORDER:
            frame = stack[-1]
            sequence = ORDER[frame[0]]
            if name not in sequence or (name != "tr" and name in frame[3]):
                _stop()
            index = sequence.index(name)
            frame[2] |= index < frame[1]
            frame[1] = index
            frame[3].add(name)
        separator = name == "footnote" and attrs.get(W + "type") in (
            "separator", "continuationSeparator")
        if name == "footnoteRef" and any(f[4] for f in stack):
            counts["separator_markers"] += 1
        stack.append([name, -1, False, set(), separator, None])

    def chars(value):
        if stack and stack[-1][0] == "t":
            counts["embedded_breaks"] += value.count("\n") + value.count("\r")
            if value.strip("\r\n"):
                stack[-1][5] = "text"
            elif value and stack[-1][5] is None:
                stack[-1][5] = "newline"

    def end(_):
        name, _, reversed_order, seen, _, content = stack.pop()
        if name == "t" and content:
            record("newline" if content == "newline" else None)
        if name == "p":
            paragraphs.pop()
        if name == "tbl" and not {"tr", "tblGrid"} <= seen:
            _stop()
        if reversed_order:
            counts["table_order"] += 1

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = chars
    parser.Parse(payload, True)
    if root == "document" and not body:
        _stop()


def _base(state, reason):
    return {"state": state, "reason": reason, "local_only": True, "payable": False}


def inspect_bytes(data: bytes) -> dict:
    """Check known patterns in memory. Returns counts only. No document identifiers."""
    if not isinstance(data, bytes) or not 0 < len(data) <= LIMIT:
        return _base("blocked", "size_or_type")
    counts = {"embedded_breaks": 0, "table_order": 0, "separator_markers": 0}
    try:
        if not data.startswith(b"PK\x03\x04"):
            _stop()
        with zipfile.ZipFile(io.BytesIO(data)) as doc:
            items = doc.infolist()
            if len(items) > 512 or sum(i.file_size for i in items) > 24 * 1024**2:
                _stop()
            names = set()
            for item in items:
                key = item.filename.casefold()
                if (key in names or item.orig_filename != item.filename or key.startswith("/")
                        or ".." in key.split("/") or "\\" in key or ":" in key
                        or item.file_size > 8 * 1024**2 or item.flag_bits & 1
                        or item.compress_type not in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED)
                        or key.endswith((".bin", ".exe")) or "/embeddings/" in key
                        or "/activex/" in key):
                    _stop()
                names.add(key)
            need = {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
            if not need.issubset(doc.namelist()):
                _stop()
            budget = [250_000]
            notes, references = set(), set()
            for item in items:
                if PART.fullmatch(item.filename):
                    _parse(doc.read(item), item.filename, counts, budget, notes, references)
                elif item.filename in {"[Content_Types].xml", "docProps/app.xml"} or item.filename.endswith(".rels"):
                    _metadata(doc.read(item), item.filename, budget)
            if not references.issubset(notes):
                _stop()
    except _AmbiguousBreaks:
        return {**_base("blocked", "ambiguous_breaks"),
                "next": "Newlines sit beside explicit Word breaks. Review line endings locally to avoid duplicating breaks."}
    except (ValueError, RuntimeError, OSError, EOFError, zipfile.BadZipFile, LookupError,
            OverflowError, expat.ExpatError, zlib.error, NotImplementedError):
        return _base("blocked", "malformed_or_unsupported")
    if counts["embedded_breaks"] or counts["table_order"]:
        result = _base("review", "inspect_in_word")
        result["next"] = ("Check the visible output. Prefer regeneration when possible. "
                          "An approved online eligibility check is separate.")
        result["guide"] = GUIDE
    elif counts["separator_markers"]:
        result = _base("review", "separator_only")
    else:
        result = _base("no_signal", "limited_coverage")
    return {**result, "counts": counts}


def check(path) -> dict:
    """Check a trusted local path after export. No upload, in-place edit or signing."""
    try:
        p = Path(path)
        if p.suffix.lower() != ".docx" or str(p).startswith(("//", "\\\\")):
            _stop()
        for part in (*reversed(p.parents), p):
            info = part.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                _stop()
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= LIMIT:
            _stop()
        with p.open("rb") as src:
            return inspect_bytes(src.read(LIMIT + 1))
    except (OSError, ValueError, TypeError):
        return _base("blocked", "local_docx_required")
