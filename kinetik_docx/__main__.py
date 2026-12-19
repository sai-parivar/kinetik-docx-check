"""Usage: python -m kinetik_docx FILE.docx [--strict]"""
import argparse
import json
from . import check


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file")
    parser.add_argument("--strict", action="store_true", help="Return exit code 1 for review")
    args = parser.parse_args()
    result = check(args.file)
    print(json.dumps(result, separators=(",", ":")))
    return 2 if result["state"] == "blocked" else int(args.strict and result["state"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
