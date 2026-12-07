#!/usr/bin/env python3
"""Build deterministic problem and diagram indices from the shipped lecture HTML."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "topics"
DATA = ROOT / "data"
PROBLEM_RE = re.compile(r"^(?:P\d|Problem\s*\d|Exercise\s*\d|BV\s*\d)", re.I)


def clean(parts: list[str]) -> str:
    return " ".join(" ".join(parts).split())


@dataclass
class ParsedPage:
    headings: list[tuple[str, str, str | None]] = field(default_factory=list)
    images: list[dict] = field(default_factory=list)
    solution_count: int = 0


class CourseParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.page = ParsedPage()
        self.heading_tag: str | None = None
        self.heading_id: str | None = None
        self.heading_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag in {"h3", "h4"}:
            self.heading_tag = tag
            self.heading_id = attr.get("id")
            self.heading_parts = []
        elif tag == "img":
            self.page.images.append({"src": attr.get("src", ""), "alt": attr.get("alt", "")})
        classes = set((attr.get("class") or "").split())
        if "solution-box" in classes:
            self.page.solution_count += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == self.heading_tag:
            text = clean(self.heading_parts)
            self.page.headings.append((tag, text, self.heading_id))
            self.heading_tag = None
            self.heading_id = None
            self.heading_parts = []

    def handle_data(self, data: str) -> None:
        if self.heading_tag:
            self.heading_parts.append(data)


def parse(path: Path) -> ParsedPage:
    parser = CourseParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    return parser.page


def topic_pages() -> list[Path]:
    return sorted(TOPICS.glob("*/index.html"))


SOLUTION_SIGNAL_RE = re.compile(
    r'class=["\'][^"\']*\bsolution-box\b'
    r'|<h[2-6][^>]*>\s*(?:Solution|Answer|Proof)\b'
    r'|<strong>[^<]*(?:Solution|Answer|Proof)\b',
    re.I,
)


def problem_has_solution(raw: str, anchor: str | None, next_anchor: str | None) -> bool:
    if not anchor:
        return False
    start_match = re.search(rf'\bid=["\']{re.escape(anchor)}["\']', raw, flags=re.I)
    if not start_match:
        return False
    end = len(raw)
    if next_anchor:
        next_match = re.search(rf'\bid=["\']{re.escape(next_anchor)}["\']', raw[start_match.end():], flags=re.I)
        if next_match:
            end = start_match.end() + next_match.start()
    return bool(SOLUTION_SIGNAL_RE.search(raw[start_match.start():end]))


def build_problem_index() -> dict:
    problems = []
    for page in topic_pages():
        parsed = parse(page)
        raw = page.read_text(encoding="utf-8", errors="replace")
        topic = page.parent.name
        problem_headings = [h for h in parsed.headings if PROBLEM_RE.match(h[1])]
        n = len(problem_headings)
        for order, (_, title, anchor) in enumerate(problem_headings, start=1):
            match = re.match(r"^([A-Za-z]*\d+(?:\.\d+)?)", title)
            natural = match.group(1) if match else f"{order:02d}"
            next_anchor = problem_headings[order][2] if order < n else None
            start_match = re.search(rf'\bid=["\']{re.escape(anchor or "")}["\']', raw, flags=re.I) if anchor else None
            segment = raw[start_match.start():] if start_match else title
            if next_anchor and start_match:
                nm = re.search(rf'\bid=["\']{re.escape(next_anchor)}["\']', segment[start_match.end()-start_match.start():], flags=re.I)
                if nm:
                    segment = segment[: start_match.end()-start_match.start()+nm.start()]
            # Classify from the question surface only, never from its solution.
            segment = re.split(r'class=["\'][^"\']*\bsolution-box\b', segment, maxsplit=1, flags=re.I)[0]
            plain = re.sub(r'<[^>]+>', ' ', segment)
            plain = re.sub(r'&[a-zA-Z#0-9]+;', ' ', plain)
            prompt_l = clean([plain]).lower()
            if re.search(r"\b(implement|compute|calculate|numerically|simulate|plot|iteration|use python|cvxpy|run the|algorithm)\b", prompt_l):
                task_type = "computation"
            elif re.search(r"\b(formulate|formulation|convert|reformulate|write .* as (?:an? )?(?:lp|qp|socp|sdp)|standard form|conic form|epigraph form)\b", prompt_l):
                task_type = "formulation"
            elif re.search(r"\b(prove|proof|show that|derive|derivation|establish|verify that)\b", prompt_l):
                task_type = "proof/derivation"
            elif re.search(r"\b(counterexample|interpret|explain|compare|why|geometric|intuition|conceptual)\b", prompt_l):
                task_type = "conceptual"
            else:
                task_type = "mixed"
            problems.append({
                "id": f"{topic}:{natural}",
                "lecture": topic,
                "title": title,
                "source": str(page.relative_to(ROOT)).replace("\\", "/"),
                "anchor": anchor,
                "sequence": order,
                "taskType": task_type,
                "solutionIncluded": problem_has_solution(raw, anchor, next_anchor),
            })
    return {"schemaVersion": 4, "problemCount": len(problems), "problems": problems}


def build_diagram_index() -> dict:
    by_file: dict[str, dict] = {}
    for page in topic_pages():
        parsed = parse(page)
        source = str(page.relative_to(ROOT)).replace("\\", "/")
        for image in parsed.images:
            raw = image["src"].strip()
            if not raw or raw.startswith(("http://", "https://", "data:")):
                continue
            path = urlsplit(raw).path
            target = (page.parent / path).resolve()
            if not target.exists() or not target.is_file():
                continue
            key = str(target.relative_to(ROOT)).replace("\\", "/")
            entry = by_file.setdefault(key, {
                "id": re.sub(r"[^a-z0-9]+", "-", target.stem.lower()).strip("-"),
                "file": key,
                "description": image["alt"].strip() or target.stem.replace("-", " ").replace("_", " "),
                "sources": [],
                "generated": "static/assets/generated/" in key,
            })
            if source not in entry["sources"]:
                entry["sources"].append(source)
    diagrams = sorted(by_file.values(), key=lambda x: (x["file"], x["id"]))
    return {"schemaVersion": 2, "diagramCount": len(diagrams), "diagrams": diagrams}


def write_or_check(path: Path, payload: dict, check: bool) -> bool:
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if check:
        return path.exists() and path.read_text(encoding="utf-8") == text
    path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {
        DATA / "problems-index.json": build_problem_index(),
        DATA / "diagrams-index.json": build_diagram_index(),
    }
    drift = []
    for path, payload in outputs.items():
        if not write_or_check(path, payload, args.check):
            drift.append(str(path.relative_to(ROOT)))
    if drift:
        print("Index drift detected:")
        print("\n".join(f"- {p}" for p in drift))
        return 1
    print(("Verified" if args.check else "Built") + ": " + ", ".join(f"{p.name}={v.get('problemCount', v.get('diagramCount'))}" for p, v in outputs.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
