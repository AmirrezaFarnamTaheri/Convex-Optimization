#!/usr/bin/env python3
"""Compile static Python programs embedded in browser widget JavaScript."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSIGN_RE = re.compile(r"(?:const|let)\s+([A-Za-z_$][\w$]*)\s*=\s*`(.*?)`", re.DOTALL)


def main() -> int:
    failures: list[str] = []
    checked = 0
    for source in sorted((ROOT / "topics").rglob("*.js")):
        text = source.read_text(encoding="utf-8", errors="replace")
        for match in ASSIGN_RE.finditer(text):
            name, code = match.group(1), match.group(2)
            if "python" not in name.lower():
                continue
            checked += 1
            if "${" in code:
                failures.append(f"{source.relative_to(ROOT)}: {name} contains JavaScript interpolation; use explicit Python arguments instead")
                continue
            try:
                compile(code, f"{source}:{name}", "exec")
            except SyntaxError as exc:
                failures.append(
                    f"{source.relative_to(ROOT)}: {name} Python syntax error at embedded line {exc.lineno}: {exc.msg}"
                )
    if failures:
        print("Embedded Python failures:")
        for failure in failures:
            print(f"- {failure}")
        print(f"FAIL: {len(failures)} failures across {checked} embedded programs.")
        return 2
    print(f"OK: {checked} embedded Python programs compile as delivered to Pyodide.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
