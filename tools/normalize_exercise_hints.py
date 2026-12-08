#!/usr/bin/env python3
"""Repair exercise hints that reveal answers or exceed the first-move contract."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/problems-index.json").read_text(encoding="utf-8"))
BY_SOURCE_ANCHOR = {(p["source"], p["anchor"]): p["taskType"] for p in DATA["problems"]}

HINTS = {
    "proof/derivation": "Write the definition or optimality condition the prompt asks you to establish, then choose one theorem from this lecture that transforms it. Keep domain, rank, sign, and attainment assumptions visible while you work.",
    "formulation": "Name the decision variables and any epigraph, slack, or lifted variables before writing constraints. Check domains and signs separately; classify the resulting model only after every constraint is explicit.",
    "computation": "Write dimensions and the defining equations before calculating. Prefer a factorization or linear solve to an explicit inverse, then substitute the result into the original condition as a check.",
    "conceptual": "Restate the defining property in symbols and test one boundary or counterexample case. Use that test to identify which assumption carries the claim before revealing the worked derivation.",
    "mixed": "Separate the mathematical claim from its interpretation. Establish the defining equation or inequality first; after it checks, translate the result into geometry, statistics, or modeling language.",
}

PATTERN = re.compile(
    r'(<h3 id="(?P<anchor>exercise-[^"]+)">.*?</h3>.*?)'
    r'(?P<hint><details class="hint-box"><summary>Hint</summary><div class="hint-content">(?P<body>.*?)</div></details>)',
    re.S,
)
TAG = re.compile(r"<[^>]+>")
ANSWER_BEARING = re.compile(r"\b(?:recap|solution|the answer is|therefore the answer|key result)\b", re.I)


def plain(body: str) -> str:
    return re.sub(r"\s+", " ", TAG.sub(" ", body)).strip()


def conforms(body: str) -> bool:
    value = plain(body)
    return (
        "First move." in value
        and len(value.split()) <= 45
        and ANSWER_BEARING.search(value) is None
    )


def normalized_source(path: Path, src: str) -> tuple[str, int, int]:
    rel = path.relative_to(ROOT).as_posix()
    seen = repaired = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal seen, repaired
        seen += 1
        if conforms(match.group("body")):
            return match.group(0)
        anchor = match.group("anchor")
        task = BY_SOURCE_ANCHOR.get((rel, anchor))
        if task is None:
            raise RuntimeError(f"missing task type for {rel}#{anchor}")
        repaired += 1
        hint = (
            '<details class="hint-box"><summary>Hint</summary>'
            f'<div class="hint-content"><p><strong>First move.</strong> {HINTS[task]}</p></div></details>'
        )
        return match.group(1) + hint

    out = PATTERN.sub(repl, src)
    return out, seen, repaired


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if any hint violates the first-move contract")
    args = parser.parse_args()

    seen = repaired = 0
    changed_files: list[str] = []
    for path in sorted((ROOT / "topics").glob("*/index.html")):
        src = path.read_text(encoding="utf-8")
        out, n_seen, n_repaired = normalized_source(path, src)
        seen += n_seen
        repaired += n_repaired
        if out != src:
            changed_files.append(path.relative_to(ROOT).as_posix())
            if not args.check:
                path.write_text(out, encoding="utf-8")

    if args.check:
        if changed_files:
            print("FAIL: nonconforming exercise hints in: " + ", ".join(changed_files))
            return 1
        print(f"OK: {seen} exercise hints satisfy the non-answer first-move contract.")
        return 0

    print(f"Checked {seen} exercise hints; repaired {repaired} hints in {len(changed_files)} lecture files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
