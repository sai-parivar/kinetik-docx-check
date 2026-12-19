"""Dependency-free entry point for a checked-out copy of the project."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinetik_docx.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
