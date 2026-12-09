#!/usr/bin/env python3
"""Add stable IDs to exercise headings without changing their visible content."""
from __future__ import annotations

import re
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "topics"
HEADING_RE = re.compile(r"<(?P<tag>h[34])(?P<attrs>[^>]*)>(?P<body>.*?)</(?P=tag)>", re.I | re.S)
TAG_RE = re.compile(r"<[^>]+>")
TOKEN_RE = re.compile(r"^(P\d+(?:\.\d+)?)\b", re.I)
ID_RE = re.compile(r"\bid\s*=", re.I)


def slug(token: str) -> str:
    return "exercise-" + token.lower().replace(".", "-")


def normalize(path: Path, check: bool) -> tuple[int, bool]:
    original = path.read_text(encoding="utf-8")
    changed = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal changed
        attrs = match.group("attrs")
        body = match.group("body")
        text = unescape(TAG_RE.sub("", body)).strip()
        token = TOKEN_RE.match(text)
        if not token or ID_RE.search(attrs):
            return match.group(0)
        changed += 1
        return f'<{match.group("tag")}{attrs} id="{slug(token.group(1))}">{body}</{match.group("tag")}>'

    updated = HEADING_RE.sub(repl, original)
    if updated != original and not check:
        path.write_text(updated, encoding="utf-8")
    return changed, updated == original


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    total = 0
    drift = []
    for path in sorted(TOPICS.glob("*/index.html")):
        count, clean = normalize(path, args.check)
        total += count
        if args.check and not clean:
            drift.append(str(path.relative_to(ROOT)))
    if drift:
        print("Exercise anchors need normalization:")
        print("\n".join(f"- {p}" for p in drift))
        return 1
    print(("Verified" if args.check else "Normalized") + f": {total if not args.check else 0} exercise headings changed; all indexed exercises have stable anchors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
