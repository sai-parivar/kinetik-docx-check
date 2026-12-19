"""Public API and CLI contracts using small, self-contained Word documents."""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kinetik_docx import check, inspect_bytes

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006"
DOC = "application/vnd.openxmlformats-officedocument.wordprocessingml."
RELS = "application/vnd.openxmlformats-package.relationships+xml"
PRIVATE = "PrivateText837"
CLEAN = f"<w:p><w:r><w:t>{PRIVATE}</w:t><w:br/><w:t>Again</w:t></w:r></w:p>"
REVIEW = f"<w:p><w:r><w:t>{PRIVATE}\r\nAgain</w:t></w:r></w:p>"


def word(body=CLEAN, *, extra=None):
    """Build a minimal package, including links to any optional Word parts."""
    extra = extra or {}
    overrides = []
    links = []
    section = []
    stream = io.BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("_rels/.rels", (
            f'<Relationships xmlns="{PKG}/relationships">'
            f'<Relationship Id="main" Type="{R}/officeDocument" Target="word/document.xml"/>'
            '</Relationships>'
        ))
        for part, content in extra.items():
            kind = part.rstrip("0123456789")
            tag = {"header": "hdr", "footer": "ftr", "footnotes": "footnotes"}[kind]
            archive.writestr(f"word/{part}.xml", f'<w:{tag} xmlns:w="{W}">{content}</w:{tag}>')
            links.append(f'<Relationship Id="{part}" Type="{R}/{kind}" Target="{part}.xml"/>')
            overrides.append(f'<Override PartName="/word/{part}.xml" ContentType="{DOC}{kind}+xml"/>')
            if kind in ("header", "footer"):
                section.append(f'<w:{kind}Reference w:type="default" r:id="{part}"/>')
        if links:
            archive.writestr("word/_rels/document.xml.rels", (
                f'<Relationships xmlns="{PKG}/relationships">{"".join(links)}</Relationships>'
            ))
        archive.writestr("[Content_Types].xml", (
            f'<Types xmlns="{PKG}/content-types">'
            f'<Default Extension="rels" ContentType="{RELS}"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            f'<Override PartName="/word/document.xml" ContentType="{DOC}document.main+xml"/>'
            f'{"".join(overrides)}</Types>'
        ))
        archive.writestr("word/document.xml", (
            f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{body}'
            f'<w:sectPr>{"".join(section)}</w:sectPr></w:body></w:document>'
        ))
    return stream.getvalue()


class BreakAdjacencyTests(unittest.TestCase):
    def test_ambiguous_runs_blocked_without_a_paid_step(self):
        for run in ("<w:t>&#13;</w:t>", "<w:t>\n</w:t>", "<w:t>&#10;&#10;</w:t>"):
            for a, b in [(run, "<w:br/>"), ("<w:br/>", run)]:
                data = word(f"<w:p><w:r>{a}</w:r><w:r><w:rPr/><w:t/>{b}</w:r></w:p>")
                result = inspect_bytes(data)
                self.assertEqual((result["state"], result["reason"]), ("blocked", "ambiguous_breaks"))
                self.assertFalse(result["payable"])
                self.assertNotIn("guide", result)

    def test_real_text_and_separate_paragraphs_remain_reviewable(self):
        for body in ("<w:p><w:r><w:br/><w:t>A&#10;B</w:t></w:r></w:p>",
                     "<w:p><w:r><w:t>&#10;</w:t></w:r></w:p><w:p><w:r><w:br/></w:r></w:p>",
                     "<w:p><w:r><w:br/><w:tab/><w:t>&#10;</w:t></w:r></w:p>"):
            self.assertEqual(inspect_bytes(word(body))["state"], "review")


def table(properties):
    return (
        f'<w:tbl><w:tblPr>{properties}</w:tblPr><w:tblGrid><w:gridCol w:w="1200"/></w:tblGrid>'
        '<w:tr><w:tc><w:p/></w:tc></w:tr><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl>'
    )


def notes(marker):
    return (
        '<w:footnote w:id="-1" w:type="separator"><w:p><w:r>'
        f'{marker}<w:separator/></w:r></w:p></w:footnote>'
        '<w:footnote w:id="0" w:type="continuationSeparator"><w:p><w:r>'
        '<w:continuationSeparator/></w:r></w:p></w:footnote>'
        '<w:footnote w:id="1"><w:p><w:r><w:footnoteRef/><w:t>Note</w:t></w:r></w:p></w:footnote>'
    )


NOTE_REF = '<w:p><w:r><w:footnoteReference w:id="1"/></w:r></w:p>'
SEPARATOR = word(NOTE_REF, extra={"footnotes": notes("<w:footnoteRef/>")})
SAMPLES = (
    ("no_signal", word()),
    ("review", word(REVIEW)),
    ("review", SEPARATOR),
    ("blocked", b"unreadable " + PRIVATE.encode()),
)


class MemoryTests(unittest.TestCase):
    def test_normal_word_break(self):
        result = inspect_bytes(word())
        self.assertEqual(result["state"], "no_signal")
        self.assertFalse(any(result["counts"].values()))

    def test_embedded_breaks_with_different_line_endings(self):
        for ending in ("\n", "\r\n", "\r"):
            with self.subTest(ending=ending):
                r = inspect_bytes(word(REVIEW.replace("\r\n", ending)))
                self.assertEqual(r["state"], "review")
                self.assertGreater(r["counts"]["embedded_breaks"], 0)

    def test_numbered_headers_and_footers(self):
        for name in ("header3", "footer2"):
            with self.subTest(name=name):
                r = inspect_bytes(word(extra={name: REVIEW}))
                self.assertEqual(r["state"], "review")
                self.assertGreater(r["counts"]["embedded_breaks"], 0)

    def test_table_order_and_repeated_rows(self):
        spacing = '<w:tblCellSpacing w:w="30" w:type="dxa"/>'
        layout = '<w:tblLayout w:type="fixed"/>'
        self.assertEqual(inspect_bytes(word(table(spacing + layout)))["state"], "no_signal")
        wrong = inspect_bytes(word(table(layout + spacing)))
        self.assertEqual(wrong["state"], "review")
        self.assertEqual(wrong["counts"]["table_order"], 1)

    def test_note_mark_is_normal_in_numbered_note(self):
        r = inspect_bytes(word(NOTE_REF, extra={"footnotes": notes("")}))
        self.assertEqual(r["state"], "no_signal")

    def test_separator_only_does_not_offer_a_fix(self):
        r = inspect_bytes(SEPARATOR)
        self.assertEqual((r["state"], r["reason"]), ("review", "separator_only"))
        self.assertEqual(r["counts"]["separator_markers"], 1)
        self.assertNotIn("guide", r)

    def test_real_break_takes_priority_over_separator(self):
        r = inspect_bytes(word(REVIEW + NOTE_REF, extra={"footnotes": notes("<w:footnoteRef/>")}))
        self.assertEqual((r["state"], r["reason"]), ("review", "inspect_in_word"))
        self.assertGreater(r["counts"]["separator_markers"], 0)
        self.assertGreater(r["counts"]["embedded_breaks"], 0)

    def test_unreadable_or_incomplete(self):
        for data in (b"", b"invalid", word()[:-35], word("<w:p>"), word("<w:tbl/>")):
            with self.subTest(size=len(data)):
                r = inspect_bytes(data)
                self.assertEqual(r["state"], "blocked")
                self.assertNotIn("guide", r)


class EntryPoints(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        self.file = self.folder / "-PrivateName398 & draft.DOCX"

    def checked(self, state, data):
        self.file.write_bytes(data)
        result = check(self.file)
        self.assertEqual(result["state"], state)
        self.assertIs(result["local_only"], True)
        self.assertIs(result["payable"], False)
        self.assertEqual(result, inspect_bytes(data))
        self.assert_private(json.dumps(result))
        return result

    def assert_private(self, output):
        for token in (PRIVATE, "PrivateName398", self.folder.name, str(self.file)):
            self.assertNotIn(token, output)

    def confirm(self, args, code, expected, data):
        p = subprocess.run(args, cwd=ROOT, text=True, capture_output=True, timeout=20)
        self.assert_private(p.stdout + p.stderr)
        self.assertEqual(p.returncode, code, p.stderr)
        self.assertEqual(p.stderr, "")
        self.assertEqual(json.loads(p.stdout), expected)
        self.assertEqual(self.file.read_bytes(), data)
        self.assertEqual(list(self.folder.iterdir()), [self.file])

    def test_read_only_python(self):
        for state, data in SAMPLES:
            with self.subTest(state=state):
                self.checked(state, data)
                self.assertEqual(self.file.read_bytes(), data)
                self.assertEqual(list(self.folder.iterdir()), [self.file])

    def test_missing_and_non_docx_paths(self):
        self.assertEqual(check(self.file)["state"], "blocked")
        self.assertFalse(self.file.exists())
        other = self.file.with_suffix(".txt")
        other.write_bytes(word())
        self.assertEqual(check(other)["state"], "blocked")
        self.assertEqual(list(self.folder.iterdir()), [other])

    def test_cli(self):
        for state, data in SAMPLES:
            with self.subTest(state=state):
                expected = self.checked(state, data)
                command = [sys.executable, "-IBS", "check.py", "--", str(self.file)]
                self.confirm(command, 2 if state == "blocked" else 0, expected, data)

    def test_cli_strict(self):
        for state, data in SAMPLES:
            with self.subTest(state=state):
                expected = self.checked(state, data)
                command = [sys.executable, "-IBS", "check.py", "--strict", "--", str(self.file)]
                self.confirm(command, {"blocked": 2, "review": 1, "no_signal": 0}[state], expected, data)

    @unittest.skipUnless(shutil.which("node"), "Node is unavailable")
    def test_node_wrapper(self):
        script = (
            'import {checkDocx} from "./index.mjs";'
            'const [file, python] = process.argv.slice(1);'
            'console.log(JSON.stringify(await checkDocx(file, {python})));'
        )
        for state, data in SAMPLES:
            with self.subTest(state=state):
                expected = self.checked(state, data)
                command = [shutil.which("node"), "--input-type=module", "--eval", script, "--",
                           str(self.file), sys.executable]
                self.confirm(command, 0, expected, data)


if __name__ == "__main__":
    unittest.main()
