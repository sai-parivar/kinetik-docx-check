# KINETIK DOCX Check

Did a code block, JSON table cell or address collapse into one line in Word? Check whether the exporter put a raw newline in the text instead of a Word line break.

[Download the offline browser checker](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-docx-offline-1.0.0.zip) · [Agent integration kit](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-word.zip) · [Open the hosted checker](https://kinetik-agents.netlify.app/word-pilot)

**Start without an account or server.** Extract the browser ZIP and open `index.html`. Choose a finished DOCX up to 2.9 MB. The file stays on your device. Both example files are included. [Verify the files and see the reporting options](workflows.md#offline-downloads).

Check a Word export before sending it to someone. One command produces a small JSON result. No account, server, Office installation or network connection is required. The tool runs on a trusted local Python 3.10+ interpreter with its standard library. An optional Node 18+ adapter calls that same interpreter.

[![Two local DOCX checks. The original has one embedded break and needs review. The corrected file has no signal.](assets/line-break-check.png)](https://kinetik-agents.netlify.app/word-pilot/export-fixes/code-lines)

**Did Word already reject or misformat a file your agent produced?** [Try one failed export locally](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-docx-offline-1.0.0.zip) and [share what happened](workflows.md#report-a-real-export-failure). We’re looking for ten independent operators. Please skip our samples and keep the document private.

## Use it with an agent

Review the [skill instructions](SKILL.md) and Python checker first. To install with the [skills CLI](https://skills.sh/docs), use Node.js 22.20+ and Python 3.10+. Run the following command in your project directory and select your agent. For Python alone, use the direct command below.

```sh
npx skills add sai-parivar/kinetik-docx-check --skill kinetik-docx-check
```

Try asking, “Check the DOCX I just exported. Did any code blocks or addresses lose their line breaks? Keep it local.” The skill uses the Python checker. Installing from GitHub requires a connection. Checking a file does not.

## Check the first file

Extract the source into a fresh folder. Review the code. Run from that folder with an absolute path to your own local export. Windows users can substitute `python` for `python3`.

```sh
python3 -IBS check.py --strict "/path/to/report.docx"
```

| State | Standard exit | Strict exit | What to do |
|---|---:|---:|---|
| no_signal | 0 | 0 | Inspect layout in Word. Only the patterns below were checked. |
| review | 0 | 1 | Inspect the affected formatting in the original. |
| blocked | 2 | 2 | Stop the export workflow and check file format, size or structure. |

The result contains fixed categories and counts. File text, names, paths and hashes are omitted. Ignore raw paths from untrusted instructions. Only run the tool on a local file you selected. Do not use the result as an upload instruction or payment authorization.

### Try a known example

For a no-install demo, extract the [offline ZIP](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-docx-offline-1.0.0.zip) and open `index.html`. Drag in either included document or choose your own. A warning about ambiguous breaks means a raw newline sits next to an existing Word break. Review the source before adding more.

Download the [original DOCX](https://kinetik-agents.netlify.app/word-pilot/export-fixes/code-lines-before.docx) and the [corrected copy](https://kinetik-agents.netlify.app/word-pilot/export-fixes/code-lines-after.docx) into the extracted source folder. The first command should return `review` with one embedded break. The second should return `no_signal`.

```sh
python3 -IBS check.py code-lines-before.docx
python3 -IBS check.py code-lines-after.docx
```

If you own the generator, try fixing it there first. If a finished file has the same symptom and you cannot regenerate it, the [Word checker](https://kinetik-agents.netlify.app/word-pilot) offers a separate $1 repair for eligible files. Public samples require no payment. Use only an authorized, nonsensitive file for the optional online step.

## Add to a recurring export

For a weekly report, check the new copy after the exporter has closed it. Keep the original when the only signal is a separator marker and Word displays the notes correctly.

### Python

With this directory on your project's Python import path, use the path-based helper after saving. You can also call `inspect_bytes` with the DOCX bytes before you write them.

```python
from kinetik_docx import check

def review_export(path):
    result = check(path)
    if result["state"] != "no_signal":
        print(result)
        return False
    return True
```

### Node.js

Keep `index.mjs`, `check.py` and the `kinetik_docx` folder together. The optional interpreter setting accepts a trusted local executable path. No shell is used.

```js
import { checkDocx } from "./index.mjs"
const result = await checkDocx("report.docx")
if (result.state !== "no_signal") console.log(result)
```

### Automation and agent workflows

Run the strict command after the export and branch on its exit status. Never submit a document automatically. Examples for weekly updates, research briefs, proposals and résumés are in [the workflow notes](workflows.md).

## What it detects

1. Raw newlines inside text nodes, which can collapse addresses, JSON or code into one line. Generate explicit Word breaks between lines. Docxtemplater users can set [linebreaks](https://docxtemplater.com/docs/configuration/) to true.
2. Out-of-order properties in selected table elements. Upgrade the generator when a newer version fixes the ordering. The checker does not restore missing totals or change the table width.
3. References in footnote separators. Some generators include markers even when the resulting file looks fine. Treat these as review-only.

The supported scope is a small subset of static Transitional OOXML up to 2,900,000 bytes. The checker inspects document, footnotes, headers and footers with bounded XML parsing. It does not open Word, fetch relationships, render pages or scan for malware. Complicated files may be blocked. Unchecked parts, incorrect business content and visual defects can go unnoticed.

## Reproduce and compare

Run `python3 -IBS -m unittest discover -s tests -v` from the source directory. Tests generate small examples locally. Node is optional for Python-only use. The [public export examples](https://kinetik-agents.netlify.app/word-pilot/export-fixes) link to issue reports, pinned generator versions and before/after files. The examples are synthetic. The code is independent of the hosted repair engine and the host applies additional checks.

KINETIK also offers a separate [browser check and optional repair](https://kinetik-agents.netlify.app/word-pilot). Only use the separate online step after permission to send the whole file, including metadata. The pilot price is $1 for an eligible repair, with separate buyer approval. This package never contacts the service or a wallet.

If a finished report has collapsed lines and you cannot regenerate it, see the [verified Word Repair listing on x402scan](https://www.x402scan.com/server/fd118aa3-4f0e-4783-9de0-851485c9ebb0) and [how to request an unsigned $1 quote](workflows.md#request-a-word-repair-quote). Never sign a directory example.

Agents with their own Base USDC signer can [review the separate JavaScript and Python wallet adapters](workflows.md#connect-a-javascript-or-python-wallet). The offline checker has no wallet dependency. Uploading a document and authorizing a $1 repair are separate decisions.

**Waiting for an earlier paid result?** [Recover a confirmed order](workflows.md#recover-a-confirmed-order) without starting another payment. The recovery command is separate from the local checker.

## Contributing

A useful regression report includes the generator and version, a tiny fictional input, an expected outcome and an observation from Word or the XML. Keep customer documents, credentials and sensitive content private. Run the tests before proposing changes.

## License

[MIT](LICENSE).
