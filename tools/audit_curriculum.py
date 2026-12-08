#!/usr/bin/env python3
"""Produce a deterministic structural/content audit for every lecture surface."""
from __future__ import annotations

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "topics"
OUT = ROOT / "data" / "curriculum-audit.json"
WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9'’-]*\b")
PROBLEM_RE = re.compile(r"^(?:P\d|Problem\s*\d|Exercise\s*\d|BV\s*\d)", re.I)


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.text: list[str] = []
        self.heading_tag: str | None = None
        self.heading_parts: list[str] = []
        self.headings: list[str] = []
        self.problem_titles: list[str] = []
        self.problem_headings: list[tuple[str, str | None]] = []
        self.heading_id: str | None = None
        self.solution_count = 0
        self.images = 0
        self.images_missing_alt = 0
        self.buttons = 0
        self.unnamed_buttons = 0
        self.ids: list[str] = []
        self.module_scripts = 0
        self.has_main = False
        self.has_lang = False
        self.button_depth = 0
        self.button_text: list[str] = []
        self.current_button_attrs: dict[str, str | None] = {}

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = dict(attrs_list)
        if tag in {"script", "style"}:
            self.skip_depth += 1
        if tag == "html" and attrs.get("lang"):
            self.has_lang = True
        if tag == "main":
            self.has_main = True
        if attrs.get("id"):
            self.ids.append(attrs["id"] or "")
        if tag in {"h2", "h3", "h4"}:
            self.heading_tag = tag
            self.heading_id = attrs.get("id")
            self.heading_parts = []
        classes = set((attrs.get("class") or "").split())
        if "solution-box" in classes:
            self.solution_count += 1
        if tag == "img":
            self.images += 1
            if not (attrs.get("alt") or "").strip():
                self.images_missing_alt += 1
        if tag == "script" and (attrs.get("type") or "").lower() == "module":
            self.module_scripts += 1
        if tag == "button":
            self.buttons += 1
            self.button_depth += 1
            self.button_text = []
            self.current_button_attrs = attrs

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.skip_depth:
            self.skip_depth -= 1
        if tag == self.heading_tag:
            title = " ".join(" ".join(self.heading_parts).split())
            self.headings.append(title)
            if PROBLEM_RE.match(title):
                self.problem_titles.append(title)
                self.problem_headings.append((title, self.heading_id))
            self.heading_tag = None
            self.heading_id = None
            self.heading_parts = []
        if tag == "button" and self.button_depth:
            text = " ".join(" ".join(self.button_text).split())
            attrs = self.current_button_attrs
            if not text and not attrs.get("aria-label") and not attrs.get("title"):
                self.unnamed_buttons += 1
            self.button_depth -= 1
            self.button_text = []
            self.current_button_attrs = {}

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.text.append(data)
        if self.heading_tag:
            self.heading_parts.append(data)
        if self.button_depth:
            self.button_text.append(data)


def audit_topic(page: Path) -> dict:
    parser = AuditParser()
    raw = page.read_text(encoding="utf-8", errors="replace")
    parser.feed(raw)
    words = len(WORD_RE.findall(" ".join(parser.text)))
    solution_signal = re.compile(
        r'class=["\'][^"\']*\bsolution-box\b'
        r'|<h[2-6][^>]*>\s*(?:Solution|Answer|Proof)\b'
        r'|<strong>[^<]*(?:Solution|Answer|Proof)\b',
        re.I,
    )
    solved_exercises = 0
    for i, (_, anchor) in enumerate(parser.problem_headings):
        if not anchor:
            continue
        start = re.search(rf'\bid=["\']{re.escape(anchor)}["\']', raw, flags=re.I)
        if not start:
            continue
        end = len(raw)
        if i + 1 < len(parser.problem_headings):
            next_anchor = parser.problem_headings[i + 1][1]
            if next_anchor:
                nxt = re.search(rf'\bid=["\']{re.escape(next_anchor)}["\']', raw[start.end():], flags=re.I)
                if nxt:
                    end = start.end() + nxt.start()
        if solution_signal.search(raw[start.start():end]):
            solved_exercises += 1
    js_files = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (page.parent / "widgets" / "js").glob("*.js")) if (page.parent / "widgets" / "js").exists() else []
    widget_html = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (page.parent / "widgets").glob("*.html")) if (page.parent / "widgets").exists() else []
    duplicate_ids = sorted({x for x in parser.ids if parser.ids.count(x) > 1})
    markers = sorted(set(re.findall(r"\b(?:TODO|FIXME|TBD)\b", raw, flags=re.I)))
    flags = []
    if words < 2500:
        flags.append("low-text-depth")
    if not parser.problem_titles:
        flags.append("no-indexed-exercises")
    if solved_exercises < len(parser.problem_titles):
        flags.append("exercise-solution-gap")
    if parser.images_missing_alt:
        flags.append("image-alt-gap")
    if duplicate_ids:
        flags.append("duplicate-html-id")
    if parser.unnamed_buttons:
        flags.append("unnamed-button")
    if markers:
        flags.append("todo-marker")
    return {
        "lecture": page.parent.name,
        "source": str(page.relative_to(ROOT)).replace("\\", "/"),
        "visibleWordCount": words,
        "sectionHeadingCount": sum(1 for h in parser.headings if h),
        "exerciseCount": len(parser.problem_titles),
        "solutionBoxCount": parser.solution_count,
        "solvedExerciseCount": solved_exercises,
        "imageCount": parser.images,
        "widgetModuleCount": len(js_files),
        "standaloneWidgetPageCount": len(widget_html),
        "moduleScriptCount": parser.module_scripts,
        "accessibility": {
            "hasHtmlLang": parser.has_lang,
            "hasMain": parser.has_main,
            "imagesMissingAlt": parser.images_missing_alt,
            "unnamedButtons": parser.unnamed_buttons,
            "duplicateIds": duplicate_ids,
        },
        "markers": markers,
        "flags": flags,
    }


def build() -> dict:
    lectures = [audit_topic(p) for p in sorted(TOPICS.glob("*/index.html"))]
    notebooks = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in ROOT.rglob("*.ipynb"))
    return {
        "schemaVersion": 2,
        "lectureCount": len(lectures),
        "notebookCount": len(notebooks),
        "notebooks": notebooks,
        "totals": {
            "visibleWords": sum(x["visibleWordCount"] for x in lectures),
            "exercises": sum(x["exerciseCount"] for x in lectures),
            "solutionBoxes": sum(x["solutionBoxCount"] for x in lectures),
            "solvedExercises": sum(x["solvedExerciseCount"] for x in lectures),
            "widgetModules": sum(x["widgetModuleCount"] for x in lectures),
            "standaloneWidgetPages": sum(x["standaloneWidgetPageCount"] for x in lectures),
            "images": sum(x["imageCount"] for x in lectures),
        },
        "lectures": lectures,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    payload = build()
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("Curriculum audit drift detected. Run tools/audit_curriculum.py.")
            return 1
        print(f"Verified audit: {payload['lectureCount']} lectures, {payload['totals']['exercises']} exercises, {payload['notebookCount']} notebooks.")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"Audited {payload['lectureCount']} lectures, {payload['totals']['exercises']} exercises, {payload['notebookCount']} notebooks.")
    for lecture in payload["lectures"]:
        if lecture["flags"]:
            print(f"- {lecture['lecture']}: {', '.join(lecture['flags'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
