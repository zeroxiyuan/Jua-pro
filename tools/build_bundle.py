#!/usr/bin/env python3
"""Build the release zip (and a SHA-256 file) under dist/."""
from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", "dist", "__pycache__", ".pytest_cache"}


def main() -> int:
    version = sys.argv[1] if len(sys.argv) > 1 else "dev"
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / f"Jua-pro-{version}.zip"
    files = [p for p in sorted(ROOT.rglob("*")) if p.is_file()
             and not (set(p.relative_to(ROOT).parts) & EXCLUDED)]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, "Jua-pro/" + p.relative_to(ROOT).as_posix())
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (dist / "SHA256SUMS.txt").write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes, {len(files)} files)")
    print(digest + "  " + out.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
