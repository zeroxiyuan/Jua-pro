#!/usr/bin/env python3
"""Verify that repo-copy/ still matches the SHA-256 table in MANIFEST.md."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([0-9a-fA-F]{64})\s*\|")


def main() -> int:
    manifest = ROOT / "repo-copy" / "MANIFEST.md"
    rows = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            rows.append(m.groups())
    if not rows:
        print("no rows found in MANIFEST.md", file=sys.stderr)
        return 1
    bad = 0
    for name, size, sha in rows:
        p = ROOT / "repo-copy" / name
        if not p.is_file():
            print("MISSING", p); bad += 1; continue
        data = p.read_bytes()
        ok = len(data) == int(size) and hashlib.sha256(data).hexdigest() == sha.lower()
        print(("OK  " if ok else "MISMATCH ") + name)
        bad += 0 if ok else 1
    print(f"checked {len(rows)} files, {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
