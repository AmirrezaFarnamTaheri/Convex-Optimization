#!/usr/bin/env python3
"""Download optional third-party browser assets for the Lite source tree.

The repository intentionally ships only the small Pyodide loader. Run with
--pyodide to materialize a complete offline runtime and its package closure.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "static" / "lib"
PYODIDE_VERSION = "0.26.4"
D3_VERSION = "7.9.0"
THREE_VERSION = "0.128.0"
KATEX_VERSION = "0.16.9"
PRISM_VERSION = "1.29.0"


def download(url: str, dest: Path, *, force: bool = False) -> None:
    if dest.exists() and dest.stat().st_size > 0 and not force:
        print(f"keep  {dest.relative_to(ROOT)}")
        return
    print(f"fetch {url}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = Request(url, headers={"User-Agent": "convex-optimization-lite-asset-fetcher/1"})
    with urlopen(req, timeout=60) as response, dest.open("wb") as out:
        out.write(response.read())


def setup_web_libraries(force: bool) -> None:
    # Keep d3.esm.js as our local bridge; refresh only the complete UMD runtime.
    download(f"https://cdn.jsdelivr.net/npm/d3@{D3_VERSION}/dist/d3.min.js", LIB / "d3" / "d3.min.js", force=force)
    download("https://cdn.jsdelivr.net/npm/d3-polygon@3.0.1/+esm", LIB / "d3" / "d3-polygon.esm.js", force=force)

    three_base = f"https://cdn.jsdelivr.net/npm/three@{THREE_VERSION}"
    download(f"{three_base}/build/three.module.js", LIB / "three" / "three.module.js", force=force)
    download(f"{three_base}/build/three.min.js", LIB / "three" / "three.min.js", force=force)
    orbit = LIB / "three" / "examples" / "jsm" / "controls" / "OrbitControls.js"
    download(f"{three_base}/examples/jsm/controls/OrbitControls.js", orbit, force=force)
    # Official Three.js examples import from ../../../build/three.module.js, while
    # this compact source tree stores the module at static/lib/three/three.module.js.
    # Normalize that import after every refresh so --web/--force cannot break it.
    orbit_text = orbit.read_text(encoding="utf-8")
    orbit_text = orbit_text.replace("../../../build/three.module.js", "../../../three.module.js")
    orbit_text = orbit_text.replace("from 'three'", "from '../../../three.module.js'")
    orbit.write_text(orbit_text, encoding="utf-8")

    katex_base = f"https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist"
    for name in ["katex.min.js", "katex.min.css", "contrib/auto-render.min.js"]:
        download(f"{katex_base}/{name}", LIB / "katex" / name, force=force)
    for font in [
        "KaTeX_AMS-Regular.woff2", "KaTeX_Caligraphic-Bold.woff2", "KaTeX_Caligraphic-Regular.woff2",
        "KaTeX_Fraktur-Bold.woff2", "KaTeX_Fraktur-Regular.woff2", "KaTeX_Main-Bold.woff2",
        "KaTeX_Main-BoldItalic.woff2", "KaTeX_Main-Italic.woff2", "KaTeX_Main-Regular.woff2",
        "KaTeX_Math-BoldItalic.woff2", "KaTeX_Math-Italic.woff2", "KaTeX_SansSerif-Bold.woff2",
        "KaTeX_SansSerif-Italic.woff2", "KaTeX_SansSerif-Regular.woff2", "KaTeX_Script-Regular.woff2",
        "KaTeX_Size1-Regular.woff2", "KaTeX_Size2-Regular.woff2", "KaTeX_Size3-Regular.woff2",
        "KaTeX_Size4-Regular.woff2", "KaTeX_Typewriter-Regular.woff2",
    ]:
        download(f"{katex_base}/fonts/{font}", LIB / "katex" / "fonts" / font, force=force)

    prism = f"https://cdnjs.cloudflare.com/ajax/libs/prism/{PRISM_VERSION}"
    for source, target in [
        ("prism.min.js", "prism.min.js"),
        ("themes/prism.min.css", "prism.min.css"),
        ("components/prism-python.min.js", "components/prism-python.min.js"),
    ]:
        download(f"{prism}/{source}", LIB / "prism" / target, force=force)
    download("https://cdn.jsdelivr.net/npm/marked/marked.min.js", LIB / "marked" / "marked.min.js", force=force)


def setup_pyodide(force: bool) -> None:
    base = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full"
    out = LIB / "pyodide"
    for name in ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide-lock.json", "python_stdlib.zip"]:
        download(f"{base}/{name}", out / name, force=force)

    lock = json.loads((out / "pyodide-lock.json").read_text(encoding="utf-8"))
    packages = lock["packages"]
    requested = ["numpy", "scipy", "scikit-learn", "scikit-image", "micropip", "packaging"]
    queue = list(requested)
    seen: set[str] = set()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        seen.add(name)
        info = packages.get(name)
        if info is None:
            print(f"warn  package not in Pyodide lock: {name}")
            continue
        download(f"{base}/{info['file_name']}", out / info["file_name"], force=force)
        queue.extend(dep for dep in info.get("depends", []) if dep not in seen)
    print(f"Pyodide offline package closure: {len(seen)} package names considered")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", action="store_true", help="refresh D3/Three/KaTeX/Prism/Marked assets")
    ap.add_argument("--pyodide", action="store_true", help="download the complete offline Pyodide runtime and package closure")
    ap.add_argument("--all", action="store_true", help="run both asset groups")
    ap.add_argument("--force", action="store_true", help="replace existing non-empty files")
    args = ap.parse_args()
    if not (args.web or args.pyodide or args.all):
        ap.error("choose --web, --pyodide, or --all")
    if args.web or args.all:
        setup_web_libraries(args.force)
    if args.pyodide or args.all:
        setup_pyodide(args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
