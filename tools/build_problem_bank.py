#!/usr/bin/env python3
"""Generate a source-backed navigation page over the solved exercise corpus."""
from __future__ import annotations

import argparse
import html
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "data" / "problems-index.json"
OUT = ROOT / "problem-bank.html"
TASK_LABELS = {
    "proof/derivation": "Proof / derivation",
    "formulation": "Formulation",
    "computation": "Computation",
    "conceptual": "Conceptual",
    "mixed": "Mixed",
}


def lecture_title(slug: str) -> str:
    number, name = slug.split("-", 1)
    return f"{number}. {name.replace('-', ' ').title()}"


def build() -> str:
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    grouped: dict[str, list[dict]] = defaultdict(list)
    for problem in data["problems"]:
        grouped[problem["lecture"]].append(problem)

    sections = []
    for lecture in sorted(grouped):
        items = []
        for p in sorted(grouped[lecture], key=lambda x: x.get("sequence", 0)):
            href = f'{p["source"]}#{p["anchor"]}' if p.get("anchor") else p["source"]
            solved = "Solved" if p.get("solutionIncluded") else "Solution pending"
            kind = TASK_LABELS.get(p.get("taskType", "mixed"), "Mixed")
            items.append(
                f'<li><a href="{html.escape(href, quote=True)}">{html.escape(p["title"])}</a>'
                f' <span class="tag">{html.escape(kind)}</span> <span class="tag">{solved}</span></li>'
            )
        sections.append(
            f'<section class="section-card" id="lecture-{lecture[:2]}"><h2>{html.escape(lecture_title(lecture))}</h2>'
            f'<ol class="problem-list">{"".join(items)}</ol></section>'
        )

    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Problem Bank — Convex Optimization</title>
<link rel="stylesheet" href="static/css/convex-unified.css">
<script src="static/lib/katex/katex.min.js"></script><script defer src="static/lib/katex/contrib/auto-render.min.js"></script><link rel="stylesheet" href="static/lib/katex/katex.min.css">
<script src="static/lib/feather/feather.min.js"></script>
<style>
.problem-list{{padding-left:1.5rem}} .problem-list li{{margin:.65rem 0;line-height:1.5}} .problem-list .tag{{font-size:.72rem;margin-left:.35rem}}
</style></head><body>
<a href="#main" class="skip-link">Skip to content</a>
<header class="site-header sticky"><div class="container header-inner"><div class="brand"><a href="index.html">Convex Optimization</a></div><nav class="nav" aria-label="Resource navigation"><a href="index.html">Lectures</a><a href="syllabus.html">Syllabus</a><a href="proofs.html">Proofs</a><a href="case-studies.html">Case studies</a><a href="advanced-topics.html">Advanced</a></nav></div></header>
<div class="page-layout"><aside class="sidebar"><nav id="toc" aria-label="On this page"></nav></aside><main id="main" class="container content">
<section class="hero-section"><p class="eyebrow">Practice · {data['problemCount']} solved exercises</p><h1>Problem Bank</h1><p class="lead">Every exercise has a stable deep link and a checked solution boundary. Task tags describe the form of work the question asks for; they are not difficulty ratings. The earlier positional Warmup/Application/Challenge labels were removed because ordering inside a lecture is not evidence of cognitive difficulty. Hints remain collapsed on lecture pages until you choose to reveal them.</p></section>
{''.join(sections)}
</main></div>
<script src="static/js/math-renderer.js"></script><script src="static/js/ui.js"></script><script src="static/js/toc.js"></script><script>document.addEventListener('DOMContentLoaded',()=>{{if(window.feather)feather.replace();}});</script>
</body></html>\n'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("Problem bank drift detected. Run tools/build_problem_bank.py.")
            return 1
        print("Verified problem bank: generated from data/problems-index.json.")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print("Built problem-bank.html.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
