#!/usr/bin/env python3
"""Lightweight structure check for the Ollama Modelfile shipped in this repo.

GitHub-hosted runners do not have Ollama installed, so this stays deliberately
small: one FROM, PARAMETER lines, and a closed triple-quoted SYSTEM block, with
no stray top-level Markdown that would make `ollama create` reject the file.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

KNOWN = {"FROM", "PARAMETER", "SYSTEM", "LICENSE", "TEMPLATE", "ADAPTER", "MESSAGE"}


def parse(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    directives = []
    errors = []
    i = 0
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        i += 1
        if not s or s.startswith("#"):
            continue
        head = s.split(None, 1)[0].upper()
        if head not in KNOWN:
            errors.append(f"line {i}: unexpected top-level text: {raw!r}")
            continue
        rest = s[len(head):].strip()
        if head in {"SYSTEM", "LICENSE"}:
            if not rest.startswith('"""'):
                errors.append(f"line {i}: {head} must open with triple quotes")
                continue
            body = rest[3:]
            if '"""' in body:
                value = body.split('"""', 1)[0]
            else:
                chunks = [body]
                while i < len(lines) and '"""' not in lines[i]:
                    chunks.append(lines[i])
                    i += 1
                if i >= len(lines):
                    errors.append(f"{head} block is never closed")
                    continue
                chunks.append(lines[i].split('"""', 1)[0])
                i += 1
                value = "\n".join(chunks)
            directives.append((head, value))
        else:
            if not rest:
                errors.append(f"line {i}: {head} has no argument")
            directives.append((head, rest))
    return directives, errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default="ollama/Modelfile")
    args = ap.parse_args()
    directives, errors = parse(Path(args.path))

    froms = [v for k, v in directives if k == "FROM"]
    systems = [v for k, v in directives if k == "SYSTEM"]
    params = {}
    for k, v in directives:
        if k == "PARAMETER":
            bits = v.split(None, 1)
            if len(bits) != 2:
                errors.append(f"bad PARAMETER line: {v!r}")
            else:
                params[bits[0].lower()] = bits[1]

    if len(froms) != 1 or not froms[0]:
        errors.append(f"expected exactly one non-empty FROM, got {froms!r}")
    if not systems or not systems[0].strip():
        errors.append("missing SYSTEM prompt")
    elif "硬性边界" not in systems[0]:
        errors.append("restored safety boundary is missing from SYSTEM")
    for key in ("temperature", "top_p", "num_ctx"):
        if key not in params:
            errors.append(f"missing PARAMETER {key}")

    if errors:
        print("Modelfile validation FAILED:", file=sys.stderr)
        for e in errors:
            print(" - " + e, file=sys.stderr)
        return 1
    print(f"OK: {args.path} — FROM={froms[0]!r}, SYSTEM={len(systems[0])} chars, PARAMETERs={params}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
