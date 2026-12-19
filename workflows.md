# Add one check after export

Run this tool in the step that receives the completed file. Accept only a path from your own trusted job. Preserve the source and place the file on hold for manual review if the exit status is nonzero. The scanner itself never writes a corrected copy.

| Output | What to compare | When to regenerate |
|---|---|---|
| Weekly engineering report | Do the lines in the code block stay separate? | Use proper breaks for each line in the HTML or Word converter. |
| Research brief | Do the real footnotes still reference the right statements? | Investigate missing notes at the source. Separator markers alone may be harmless. |
| Proposal | Check pricing rows against the original estimate. | Missing values need the source data. A table order fix cannot restore them. |
| Résumé | Check line breaks in labels and the address. | Enable the exporter's multiline option when available. |

## Local job example

```sh
python3 -IBS check.py --strict "$REPORT_PATH"
```

With a CI runner, keep the input on your own runner. Do not enable public uploads or verbose logs for private files. Only the JSON categories and exit status are needed to decide whether to pause.

## Raise a useful problem

Describe a real symptom first. For merged lines look for a raw newline in Word text rather than an explicit break in a run. For a table, identify which property is misplaced. Check the original in Word before requesting any external action. An agent must stop if it lacks approval to share a file or spend money.
