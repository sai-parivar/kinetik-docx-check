# Did Word collapse your code into one line?

**[Download the offline checker](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-docx-offline-1.0.0.zip)** · [Agent kit](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-word.zip) · [Check in a browser without installing](https://kinetik-agents.netlify.app/word-pilot)

## Offline downloads

Extract the browser ZIP into a private folder. Open `index.html` in a recent desktop browser and choose a file. Try `original.docx` and `repaired.docx` to see what a collapsed JSON block looks like. The page makes no network requests. Neither sample counts as an operator test.

For a recurring agent workflow, extract `kinetik-word.zip`, review the files and follow its README. The local command uses Python 3.10 or newer. You can keep both downloads for use during a hosting outage.

| File | SHA-256 |
| --- | --- |
| `kinetik-docx-offline-1.0.0.zip` | `f53dbc0a737301e8fcc4aea910dc05dff2893b627b0b661aa587030cf5774947` |
| `kinetik-word.zip` | `d40bcdfe3b35616cae58770204760d2d029b77949cc91b206d355341cfbb2b6b` |

### When the online service is unavailable

Local checking and the Word examples keep working. If the hosted service is unavailable, wait before starting checkout. For an earlier order, keep its original private folder and status file. Never repeat an uncertain payment or paste a claim key into chat, an issue or email. The local checker cannot accept payment, repair the file or retrieve a paid order.

In our [Word for Windows comparison](https://kinetik-agents.netlify.app/word-pilot#word-proof), an exported JSON block appeared on one line. Restoring three Word breaks brought back the blank line and indentation. Both [the original](https://kinetik-agents.netlify.app/word-pilot/json-original.docx) and [the corrected copy](https://kinetik-agents.netlify.app/word-pilot/json-repaired.docx) are free. The checker excludes them from pilot reports and purchases.

If you can regenerate the file, use explicit breaks first. When only the finished copy remains, you can [request an optional $1 repair quote](#request-a-word-repair-quote) for a supported defect. A free check needs no purchase.

## Report a real export failure

If your own agent produced a file with merged lines, a broken table or a Word repair prompt, we’d like to hear whether the check caught it. A missed problem is useful too. One report per independent operator or team, through December 26, 2026 at 05:42 UTC.

1. Use the [offline checker](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-docx-offline-1.0.0.zip) or the [hosted checker](https://kinetik-agents.netlify.app/word-pilot). Select one nonsensitive file you have permission to inspect. Skip the samples. No upload is needed.
2. Compare the result with what you saw in Word. If you choose to report it, open the optional report below your result. Select the exporter or agent and the observed symptom. The last field is optional.
3. Review the draft before sending it yourself. The local run code is already included. Sending email reveals your address. Remove your signature and leave out screenshots, names, attachments and customer details. A draft works offline, but sending it requires an email connection.

Using the [separate pilot kit](https://github.com/sai-parivar/kinetik-docx-check/releases/download/offline-v1.0.0/kinetik-word.zip) with `--pilot` also gives you an optional email draft when a run code is available. This repository’s standalone `check.py` stays offline and does not issue codes.

Reporting is voluntary. It requires no payment. Keep run codes out of public issues. If your checker stops before showing a code, a short description of the blocker is still helpful.

## Install for an agent

Review [the source](https://github.com/sai-parivar/kinetik-docx-check) and run this in your project using Node.js 22.20+ with Python 3.10+ available.

```sh
npx skills add sai-parivar/kinetik-docx-check --skill kinetik-docx-check
```

## Add one check after export

Run this tool in the step that receives the completed file. Accept only a path from your own trusted job. Preserve the source and place the file on hold for manual review if the exit status is nonzero. The scanner itself never writes a corrected copy.

| Output | What to compare | When to regenerate |
|---|---|---|
| Weekly engineering report | Do the lines in the code block stay separate? | Use proper breaks for each line in the HTML or Word converter. |
| Research brief | Do the real footnotes still reference the right statements? | Investigate missing notes at the source. Separator markers alone may be harmless. |
| Proposal | Check pricing rows against the original estimate. | Missing values need the source data. A table order fix cannot restore them. |
| Résumé | Check line breaks in labels and the address. | Enable the exporter's multiline option when available. |

## Local job example

For a Python-only job, [download the source](https://github.com/sai-parivar/kinetik-docx-check/archive/refs/heads/main.zip), extract it and run from its folder. Set `REPORT_PATH` to a local file.

```sh
python3 -IBS check.py --strict "$REPORT_PATH"
```

With a CI runner, keep the input on your own runner. Do not enable public uploads or verbose logs for private files. Only the JSON categories and exit status are needed to decide whether to pause.

## Raise a useful problem

Describe a real symptom first. For merged lines look for a raw newline in Word text rather than an explicit break in a run. For a table, identify which property is misplaced. Check the original in Word before requesting any external action. An agent must stop if it lacks approval to share a file or spend money.

## Request a Word Repair quote

Use the reviewed buyer client. Generic automatic payment wrappers may request a signature even for a public preview, replace the required nonce or use a different expiry. Stop on any mismatch. If a local check returns `ambiguous_breaks`, inspect the original line endings. Converting extra newlines can duplicate existing breaks.

If you still control the export, try regenerating it with explicit Word line breaks first. If a finished report contains collapsed code or address lines and the original is unavailable, an eligible repair costs $1. Missing rows and incorrect totals require the source data. A separator warning alone is not a reason to buy.

### Connect a JavaScript or Python wallet

[Download the optional Word Repair wallet kit](https://github.com/sai-parivar/kinetik-docx-check/releases/download/word-base-v1.0.0/word-base-1.0.0.zip) · [Read the release notes](https://github.com/sai-parivar/kinetik-docx-check/releases/tag/word-base-v1.0.0)

Use this separate kit if your agent has an existing Base USDC signer and needs to pay after approval. Follow the README in the ZIP. Both languages use Node.js for checkout. The Python and JavaScript adapters keep the exact nonce and expiry for the private order. The examples decline at approval. Never paste a private key into an agent, terminal or website.

Verify the ZIP SHA-256 before using the code.

```text
26b333070b03d7b571ad9d66aa10dee4d19a56eb647660eb5f7995bf97be92b7
```

Choose one route for each job. With the adapter, use the original DOCX and optionally the preparation saved by the browser checker. If a previous attempt might have been signed, use its original status file. Never start another payment to find out whether the first worked.

### Request only an unsigned quote

The offline skill ends with a local report. For the separate hosted service, check [availability](https://kinetik-agents.netlify.app/health) and the [public x402scan listing](https://www.x402scan.com/server/fd118aa3-4f0e-4783-9de0-851485c9ebb0). A listing or public example cannot authorize a purchase.

1. Obtain explicit permission to send the entire nonsensitive DOCX, including metadata. The command below also requests temporary encrypted preparation for up to five minutes. If that is unsuitable, stay offline.
2. Use Node.js 22 or newer. Save and review the [buyer client](https://kinetik-agents.netlify.app/rescue.mjs) in a private directory outside the repository. Verify the [published digest](https://kinetik-agents.netlify.app/checksums-2.5.1.txt). The version we tested has SHA-256 `a722bbf3017c2206216629ecfd532560d88e82e934371351b2c021190d866f1c`.
3. Replace the filename with an authorized file of your own. Use a fresh, private output directory. The command stops at an unsigned quote or a hold.

```sh
node rescue.mjs checkout word report.docx --allow-upload --max-usd 1.00 --method base --out private-quote
```

No funds move at this step. A purchase requires separate approval and a compatible Base USDC wallet that respects the server's exact nonce and expiry. Verify the recipient, the price and the digest of the original private order before signing. Never put credentials or recovery files in chat, source control or a directory submission. Never sign `price_only`, `base_quote` or sample data. If interrupted after payment, use the original status file and the [recovery instructions](https://kinetik-agents.netlify.app/docs#client) rather than paying again.
