#!/usr/bin/env python3
"""Verify that literal JavaScript module imports stay resolvable inside the source tree."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMPORT_RE = re.compile(
    r"(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s*)[\"']([^\"']+)[\"']",
    re.MULTILINE,
)
EXCLUDE_PARTS = {"node_modules", ".git"}


def resolve_import(source: Path, spec: str) -> Path | None:
    if spec.startswith(("http://", "https://", "//", "data:")):
        return None
    if spec.startswith("/"):
        return ROOT / spec.lstrip("/")
    if spec.startswith("."):
        return (source.parent / spec).resolve()
    # Bare module specifiers need an import map/bundler. This static site has neither
    # globally, so treat them as unresolved.
    return Path(f"<bare>/{spec}")


def main() -> int:
    failures: list[str] = []
    checked = 0
    external_imports: list[tuple[Path, str]] = []
    for source in sorted(ROOT.rglob("*.js")):
        if any(part in EXCLUDE_PARTS for part in source.parts):
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        for spec in IMPORT_RE.findall(text):
            checked += 1
            if spec.startswith(("http://", "https://", "//")):
                external_imports.append((source, spec))
                continue
            target = resolve_import(source, spec)
            if target is None:
                continue
            if str(target).startswith("<bare>"):
                failures.append(f"{source.relative_to(ROOT)}: bare import {spec!r}")
                continue
            if not target.exists():
                failures.append(
                    f"{source.relative_to(ROOT)}: {spec!r} -> missing {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}"
                )
    if external_imports:
        for source, spec in external_imports:
            failures.append(f"{source.relative_to(ROOT)}: external module import {spec!r}")
    if failures:
        print("JavaScript module dependency failures:")
        for failure in failures:
            print(f"- {failure}")
        print(f"FAIL: {len(failures)} failures across {checked} literal module imports.")
        return 2
    print(f"OK: {checked} literal JavaScript module imports resolve locally; no bare or external module imports found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
