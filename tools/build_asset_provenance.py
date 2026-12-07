#!/usr/bin/env python3
"""Build or verify the repository media-provenance ledger.

Every shipped media asset in the Lite release is generated deterministically
from project source. The collector fails closed if media appears outside the
generated asset set.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "asset-provenance.csv"
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf"}
FIELDS = ["path", "sha256", "bytes", "provenance_status", "source_record", "notes"]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def generated_paths() -> set[str]:
    data = json.loads((ROOT / "data" / "generated-figures.json").read_text(encoding="utf-8"))
    rows = data if isinstance(data, list) else data.get("figures", [])
    result: set[str] = set()
    for row in rows:
        raw = row.get("path") or row.get("output") or row.get("file")
        if raw:
            result.add(Path(raw).as_posix())
    for p in (ROOT / "static" / "assets" / "generated").glob("*"):
        if p.is_file() and p.suffix.lower() in MEDIA:
            result.add(p.relative_to(ROOT).as_posix())
    return result


def collect_rows() -> list[dict[str, object]]:
    generated = generated_paths()
    rows: list[dict[str, object]] = []
    for p in sorted(x for x in ROOT.rglob("*") if x.is_file() and x.suffix.lower() in MEDIA):
        rel = p.relative_to(ROOT).as_posix()
        if rel not in generated or not rel.startswith("static/assets/generated/"):
            raise RuntimeError(
                f"untracked media asset {rel}: every shipped media file must be project-generated "
                "and declared in data/generated-figures.json"
            )
        status = "project-generated"
        source = "tools/generate_figures.py + data/generated-figures.json"
        notes = "Deterministically regenerated from project source."
        rows.append({
            "path": rel,
            "sha256": digest(p),
            "bytes": p.stat().st_size,
            "provenance_status": status,
            "source_record": source,
            "notes": notes,
        })
    return rows


def render(rows: list[dict[str, object]]) -> str:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the checked-in ledger differs from current media")
    args = parser.parse_args()

    content = render(collect_rows())
    if args.check:
        if not OUT.exists():
            print(f"FAIL: missing {OUT.relative_to(ROOT)}")
            return 1
        current = OUT.read_text(encoding="utf-8")
        if current != content:
            print(f"FAIL: {OUT.relative_to(ROOT)} is stale; run python tools/build_asset_provenance.py")
            return 1
        print(f"OK: {content.count(chr(10)) - 1} media provenance rows match the current tree.")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(content, encoding="utf-8", newline="")
    print(f"wrote {content.count(chr(10)) - 1} media provenance rows to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
