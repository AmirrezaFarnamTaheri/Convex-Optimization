#!/usr/bin/env python3
"""Verify local links, fragments, and structural HTML accessibility for the shipped site.

Scope of the duplicate-id rule: it reads `id="..."` attributes from the HTML source of
the shipped pages only. Identifiers created at run time are invisible to it -- for
example `static/js/toc.js` assigns ids to headings after DOMContentLoaded, and any
script that clones or appends markup can introduce ids that never appear in source.
A green result therefore means "no source-level duplicate ids", not "the live DOM has
unique ids"; confirming the latter requires real-browser DOM inspection.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
ATTR_RE = re.compile(r'''\b(href|src)\s*=\s*["']([^"']+)["']''', re.IGNORECASE)
ID_RE = re.compile(r'''\bid\s*=\s*["']([^"']+)["']''', re.IGNORECASE)


def is_external(url: str) -> bool:
    u = url.strip().lower()
    return u.startswith(("http://", "https://", "//", "mailto:", "tel:", "javascript:", "data:"))


def iter_html_paths() -> list[Path]:
    pages = sorted(ROOT.glob("*.html"))
    pages.extend(sorted(ROOT.glob("topics/*/index.html")))
    pages.extend(sorted(ROOT.glob("topics/*/widgets/*.html")))
    legacy = ROOT / "topics" / "09-duality" / "index_latest.html"
    if legacy.exists() and legacy not in pages:
        pages.append(legacy)
    return list(dict.fromkeys(pages))


def html_ids(path: Path, cache: dict[Path, set[str]]) -> set[str]:
    path = path.resolve()
    if path not in cache:
        text = path.read_text(encoding="utf-8", errors="replace")
        cache[path] = set(ID_RE.findall(text))
    return cache[path]


@dataclass(frozen=True)
class SiteIssue:
    page: str
    ref: str
    reason: str
    resolved_path: str = ""


class StructureParser(HTMLParser):
    """Collect lightweight structural accessibility facts without changing markup."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.main_count = 0
        self.ids: list[str] = []
        self.images_missing_alt = 0
        self.buttons: list[dict[str, object]] = []
        self._button_stack: list[int] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        d = {key.lower(): (value if value is not None else "") for key, value in attrs}
        if tag == "html":
            self.html_lang = d.get("lang", "").strip()
        if tag == "main":
            self.main_count += 1
        element_id = d.get("id", "").strip()
        if element_id:
            self.ids.append(element_id)
        if tag == "img" and "alt" not in d:
            self.images_missing_alt += 1
        if tag == "button":
            named_by_attr = any(d.get(name, "").strip() for name in ("aria-label", "aria-labelledby", "title"))
            self.buttons.append({"named_by_attr": named_by_attr, "text": []})
            self._button_stack.append(len(self.buttons) - 1)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "button" and self._button_stack:
            self._button_stack.pop()

    def handle_data(self, data: str) -> None:
        if self._button_stack and data.strip():
            idx = self._button_stack[-1]
            text = self.buttons[idx]["text"]
            assert isinstance(text, list)
            text.append(data.strip())


def structural_issues(page: Path, text: str) -> list[SiteIssue]:
    parser = StructureParser()
    parser.feed(text)
    rel = str(page.relative_to(ROOT))
    issues: list[SiteIssue] = []

    if not parser.html_lang:
        issues.append(SiteIssue(rel, "<html>", "missing non-empty lang attribute"))
    if parser.main_count != 1:
        issues.append(SiteIssue(rel, "<main>", f"expected exactly one main landmark, found {parser.main_count}"))
    if parser.images_missing_alt:
        issues.append(SiteIssue(rel, "<img>", f"{parser.images_missing_alt} image(s) missing alt attribute"))

    unnamed = 0
    for button in parser.buttons:
        named_by_attr = bool(button["named_by_attr"])
        text_parts = button["text"]
        has_text = bool(text_parts) if isinstance(text_parts, list) else False
        if not named_by_attr and not has_text:
            unnamed += 1
    if unnamed:
        issues.append(SiteIssue(rel, "<button>", f"{unnamed} button(s) have no accessible name"))

    duplicates = sorted(item for item, count in Counter(parser.ids).items() if count > 1)
    if duplicates:
        issues.append(SiteIssue(rel, "id=", "duplicate id(s): " + ", ".join(duplicates)))

    return issues


def resolve_target(page: Path, raw_path: str) -> Path:
    if raw_path.startswith("/"):
        return (ROOT / raw_path.lstrip("/")).resolve()
    return (page.parent / raw_path).resolve()


def check_page(page: Path, id_cache: dict[Path, set[str]]) -> tuple[int, list[SiteIssue]]:
    text = page.read_text(encoding="utf-8", errors="replace")
    issues = structural_issues(page, text)
    count = 0

    for attr, raw in ATTR_RE.findall(text):
        raw = raw.strip()
        if not raw or is_external(raw):
            continue
        count += 1
        parts = urlsplit(raw)
        raw_path = unquote(parts.path)
        fragment = unquote(parts.fragment)

        target = page.resolve() if not raw_path else resolve_target(page, raw_path)
        if target.is_dir():
            target = target / "index.html"

        try:
            target.relative_to(ROOT.resolve())
        except ValueError:
            issues.append(SiteIssue(str(page.relative_to(ROOT)), raw, "reference escapes repository root", str(target)))
            continue

        if not target.exists():
            issues.append(SiteIssue(str(page.relative_to(ROOT)), raw, "missing local target", str(target.relative_to(ROOT))))
            continue

        if attr.lower() == "href" and fragment and target.suffix.lower() in {".html", ".htm"}:
            if fragment not in html_ids(target, id_cache):
                issues.append(
                    SiteIssue(
                        str(page.relative_to(ROOT)),
                        raw,
                        f"missing fragment id #{fragment}",
                        str(target.relative_to(ROOT)),
                    )
                )

    return count, issues


def main() -> int:
    pages = iter_html_paths()
    if not pages:
        print("No pages found to verify.")
        return 1

    total_refs = 0
    issues: list[SiteIssue] = []
    cache: dict[Path, set[str]] = {}
    for page in pages:
        count, failures = check_page(page, cache)
        total_refs += count
        issues.extend(failures)

    if issues:
        print("Site verification issues detected:\n")
        for item in issues:
            print(f"- page: {item.page}")
            print(f"  ref:  {item.ref}")
            print(f"  why:  {item.reason}")
            if item.resolved_path:
                print(f"  ->    {item.resolved_path}")
        print(f"\nSummary: {len(issues)} issue(s) across {len(pages)} pages (checked {total_refs} local refs).")
        return 2

    print(
        f"OK: {len(pages)} pages verified (checked {total_refs} local refs/fragments plus lang, main, alt, button-name, and duplicate-id rules)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
