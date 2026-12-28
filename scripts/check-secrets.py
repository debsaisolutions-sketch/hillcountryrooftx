#!/usr/bin/env python3
"""Fail if current tracked files contain a Retell API key or a committed env file."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_KEY = re.compile(r"\bkey_[a-f0-9]{20,}\b", re.I)
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2"}


def tracked_files() -> list[str]:
    output = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return [line for line in output.splitlines() if line]


def main() -> int:
    problems: list[str] = []
    for rel in tracked_files():
        name = Path(rel).name
        if name == ".env" or name.startswith(".env.") and name != ".env.example":
            problems.append(f"{rel} is a committed environment file")
            continue
        path = ROOT / rel
        if path.suffix.lower() in SKIP_SUFFIXES or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for index, line in enumerate(text.splitlines(), 1):
            if API_KEY.search(line):
                problems.append(f"{rel}:{index} contains a Retell API key")
    if problems:
        print("Secret check failed:")
        for item in problems:
            print(f"  - {item}")
        return 1
    print("Secret check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
