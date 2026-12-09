#!/usr/bin/env python3
"""Verify academic, pedagogical, widget, media, and release-truth contracts.

This complements verify_site.py.  It intentionally checks semantic project
contracts that simple link/HTML validation cannot cover.  It remains static:
real-browser interaction, screen-reader behavior, visual polish, and runtime
frame rate require separate rendered QA.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "topics"
MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf"}

errors: list[str] = []
notes: list[str] = []

def fail(msg: str) -> None:
    errors.append(msg)

def text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

# --- Curriculum shape -------------------------------------------------------
lectures = sorted(p for p in TOPICS.glob("*/index.html") if p.is_file())
if len(lectures) != 17:
    fail(f"expected 17 lecture pages; found {len(lectures)}")
for p in lectures:
    s = text(p)
    if 'id="learning-handoff"' not in s:
        fail(f"missing learning handoff: {p.relative_to(ROOT)}")

notebooks = list(ROOT.rglob("*.ipynb"))
if notebooks:
    fail("notebooks appeared in a notebook-free curriculum: " + ", ".join(str(p.relative_to(ROOT)) for p in notebooks))

# --- Proof contract ---------------------------------------------------------
proofs = text(ROOT / "proofs.html")
blocks = re.findall(r'<div class="proof-box" id="proof-(\d{2})">(.*?)</div>', proofs, re.S)
if len(blocks) != 35:
    fail(f"expected 35 proof boxes; found {len(blocks)}")
ids = [int(i) for i, _ in blocks]
if ids != list(range(1, 36)):
    fail(f"proof ids are not exactly 01..35: {ids}")
for pid, block in blocks:
    if 'class="proof-status"' not in block or "Proof depth." not in block:
        fail(f"proof {pid} lacks an explicit proof-depth declaration")
    if "<strong>Assumptions.</strong>" not in block:
        fail(f"proof {pid} lacks an explicit assumptions paragraph")
    if 'class="proof-source"' not in block or "references.html#" not in block:
        fail(f"proof {pid} lacks a theorem-level reference route")
    if re.search(r'\bstandard auxiliary sequence\b|\bdetails omitted\b|\bclearly follows\b', block, re.I):
        fail(f"proof {pid} contains a proof-gap placeholder phrase")

# Guard specific corrections from the second audit.
required_proof_phrases = {
    "proof-14": "Schur complement positive-definite criterion",
    "proof-31": "Equality-constrained Newton step by Schur-complement elimination",
    "proof-34": "Define the auxiliary vector",
    "proof-35": "Lyapunov",
    "proof-13": r"\beta\ge0",
    "proof-16": r"boundary of $\operatorname{cl}\mathcal A$",
    "proof-24": r"$(A/q,(b_1+b_2)/(2q))$",
}
for anchor, phrase in required_proof_phrases.items():
    if anchor not in proofs or phrase not in proofs:
        fail(f"proof regression: {anchor} must contain {phrase!r}")

# --- Exercises --------------------------------------------------------------
problem_data = json.loads(text(ROOT / "data" / "problems-index.json"))
problems = problem_data.get("problems", [])
if problem_data.get("problemCount") != len(problems):
    fail("problemCount metadata disagrees with problems array length")
if len(problems) != 220:
    fail(f"expected 220 indexed exercises; found {len(problems)}")
if any(not p.get("solutionIncluded") for p in problems):
    missing = [p.get("id", "?") for p in problems if not p.get("solutionIncluded")]
    fail("exercises without solution blocks: " + ", ".join(missing))
if any("tier" in p for p in problems):
    fail("position-derived difficulty tier metadata reappeared")
if any(not p.get("taskType") for p in problems):
    fail("exercise task-form classification is missing")
normalized_titles: dict[str, list[str]] = {}
for problem in problems:
    title = problem.get("title", "")
    normalized = re.sub(r"^P\d+(?:\.\d+)?\s*[—:-]\s*", "", title).strip().lower()
    normalized_titles.setdefault(normalized, []).append(title)
for normalized, titles in normalized_titles.items():
    if normalized and len(titles) > 1:
        fail(f"duplicate exercise concept/title remains: {titles}")
for p in lectures:
    s = text(p)
    # Recaps are optional review material: they stay collapsed and never sit inside exercises.
    if '<div class="recap-box"' in s:
        fail(f"always-open recap box remains: {p.relative_to(ROOT)}")
    recap_opens = re.findall(r'<details\s+class="recap-box collapsible-recap"[^>]*>', s)
    recap_summaries = re.findall(r'<details\s+class="recap-box collapsible-recap"[^>]*>\s*<summary[^>]*>', s, re.S)
    if len(recap_opens) != len(recap_summaries):
        fail(f"collapsible recap lacks a summary control: {p.relative_to(ROOT)}")
    # Hints may exist, but recap boxes inside exercises are answer-leading.
    for problem in re.findall(r'<div class="problem"[^>]*>(.*?)</div>\s*</div>|<div class="problem"[^>]*>(.*?)</div>', s, re.S):
        chunk = "".join(problem)
        if 'recap-box' in chunk:
            fail(f"answer-leading recap remains inside an exercise: {p.relative_to(ROOT)}")
if any("Drill.md" in text(p) for p in ROOT.rglob("*.html")):
    fail("stale Drill.md exercise reference remains")

# Existing hints must expose a first move, not a theorem conclusion or answer.
hint_blocks: list[tuple[Path, str]] = []
for p in lectures:
    for block in re.findall(r'<details class="hint-box">.*?<div class="hint-content">(.*?)</div></details>', text(p), re.S):
        hint_blocks.append((p, block))
        plain = re.sub(r'<[^>]+>', ' ', block)
        plain = re.sub(r'\s+', ' ', plain).strip()
        if "First move." not in plain:
            fail(f"exercise hint lacks a first-move contract: {p.relative_to(ROOT)}")
        if len(plain.split()) > 45:
            fail(f"exercise hint exceeds 45 words and risks becoming an answer: {p.relative_to(ROOT)}")
        if re.search(r'\b(?:recap|solution|the answer is|therefore the answer|key result)\b', plain, re.I):
            fail(f"exercise hint contains answer-bearing language: {p.relative_to(ROOT)} :: {plain[:100]}")
if not hint_blocks:
    fail("no exercise hints were found; the staged hint layer disappeared")

# --- Known mathematical correction guards ---------------------------------
checks: list[tuple[Path, str, str]] = [
    (TOPICS / "12-geometric-problems/index.html", "smallest eigenvalue", "TLS must use the minimum Rayleigh quotient"),
    (TOPICS / "12-geometric-problems/index.html", "Affine-lifted weight formulation", "MVEE dual must retain the affine-center constraints"),
    (TOPICS / "04-convex-sets-cones/index.html", "Tietze--Nakajima Local-to-Global Convexity", "Tietze–Nakajima statement"),
    (TOPICS / "10-approximation-fitting/index.html", r"\tfrac12(u-v)^2", "Huber infimal-convolution normalization"),
    (TOPICS / "14-equality-constrained-minimization/index.html", "nullspace", "penalty curvature scope"),
    (TOPICS / "15-interior-point-methods/index.html", "c_i&gt;0", "positive-coefficient barrier example assumption"),
    (TOPICS / "08-convex-problems-conic/index.html", "Log-Det Convex Program", "MVEE log-det formulation label"),
    (TOPICS / "13-unconstrained-minimization/index.html", "Wolfe", "BFGS convergence conditions"),
    (TOPICS / "06-convex-functions-advanced/index.html", "proper extended-real-valued function", "Fenchel-Moreau properness"),
    (TOPICS / "07-convex-problems-standard/index.html", "range condition", "singular Schur-complement caveat"),
    (TOPICS / "08-convex-problems-conic/index.html", "proper-efficiency or support condition", "Pareto scalarization converse scope"),
    (TOPICS / "08-convex-problems-conic/index.html", "recession direction", "Charnes-Cooper z=0 boundary"),
    (TOPICS / "09-duality/index.html", "null-space coordinates first", "quadratic-on-hyperplane exact restriction"),
    (TOPICS / "09-duality/index.html", "naive scalar-multiplier certificate fails", "false equality S-procedure regression"),
    (TOPICS / "02-introduction/index.html", "positive-definite cone", "log-det domain"),
    (TOPICS / "06-convex-functions-advanced/index.html", "supremum of the vertical gap", "Fenchel conjugate supremum/attainment distinction"),
    (TOPICS / "10-approximation-fitting/index.html", "von Neumann's trace inequality", "Eckart-Young-Mirsky lower-bound proof"),
    (TOPICS / "10-approximation-fitting/index.html", "coordinate box", "l0/l1 convex-envelope domain"),
    (TOPICS / "10-approximation-fitting/index.html", "minimum-norm solution", "rank-deficient weighted least squares"),
    (TOPICS / "11-statistical-estimation/index.html", "full <em>column</em> rank", "logistic Hessian rank condition"),
    (TOPICS / "12-geometric-problems/index.html", "disjoint unbounded closed convex sets can have distance zero", "strict-separation compactness condition"),
    (TOPICS / "14-equality-constrained-minimization/index.html", r"(AA^\top)^\dagger", "dependent-row projection formula"),
    (TOPICS / "15-interior-point-methods/index.html", "nonempty and compact", "central-path accumulation-point assumptions"),
    (TOPICS / "15-interior-point-methods/index.html", "short-step path-following method", "self-concordant short-step complexity scope"),
    (TOPICS / "16-stochastic-online-optimization/index.html", "-b_t^T(x_t-x^*)", "biased-gradient sign and bound"),
    (TOPICS / "04-convex-sets-cones/index.html", r"for every }X\in\mathbb S_+^n", "PSD self-duality quantifier"),
    (TOPICS / "04-convex-sets-cones/index.html", "One-dimensional subspace", "closed-cone classification includes lines"),
    (TOPICS / "04-convex-sets-cones/index.html", "not be read as a universal equivalence with strong duality", "preimage-dual constraint-qualification scope"),
    (TOPICS / "02-introduction/index.html", "does <em>not</em> make every individual problem NP-hard", "convex/nonconvex complexity scope"),
    (TOPICS / "13-unconstrained-minimization/index.html", "For a differentiable convex function", "stationarity theorem differentiability scope"),
    (TOPICS / "00-linear-algebra-basics/index.html", "For a symmetric positive-definite matrix", "condition-number eigenvalue-ratio scope"),
    (TOPICS / "00-linear-algebra-basics/index.html", "shifted Hessian is positive definite", "quadratic proximal well-posedness"),
    (TOPICS / "00-linear-algebra-basics/index.html", "A general norm need not come from any inner product", "norm/projection distinction"),
    (TOPICS / "08-convex-problems-conic/index.html", "rank deficiency does not by itself rule out uniqueness", "constrained-QP uniqueness scope"),
    (TOPICS / "06-convex-functions-advanced/index.html", r"\|\nabla^2f(x)\|_{\mathrm{op}}\le L", "smoothness Hessian operator-norm criterion"),
    (TOPICS / "06-convex-functions-advanced/index.html", r"\operatorname{ri}(\mathrm{dom}f)", "subdifferential existence on relative interior"),
    (TOPICS / "13-unconstrained-minimization/index.html", r"\frac{1}{m}\|\nabla f(x)\|_2", "strong-convexity distance bound"),
    (TOPICS / "13-unconstrained-minimization/index.html", r"P13.8 — Steepest Descent in $\ell_1$ Geometry", "nonduplicated steepest-descent exercise"),
    (TOPICS / "13-unconstrained-minimization/index.html", "Lorentz reverse Cauchy inequality", "Lorentz barrier self-concordance derivation"),
    (TOPICS / "01-linear-algebra-advanced/index.html", r"\|Rx-Q^Tb\|_2^2+\|Q_\perp^Tb\|_2^2", "thin-QR least-squares orthogonal residual"),
    (TOPICS / "01-linear-algebra-advanced/index.html", "infinite ordinary condition number", "rank-deficient condition-number scope"),
    (TOPICS / "01-linear-algebra-advanced/index.html", r"\alpha=2/(L+m)", "gradient-descent condition-number factor step assumption"),
]
for p, needle, label in checks:
    if needle not in text(p):
        fail(f"math regression ({label}): missing {needle!r} in {p.relative_to(ROOT)}")

required_enrichment = {
    TOPICS / "10-approximation-fitting/index.html": 'id="model-selection-clinic"',
    TOPICS / "11-statistical-estimation/index.html": 'id="estimation-existence"',
    TOPICS / "12-geometric-problems/index.html": 'id="geometry-assumptions"',
    TOPICS / "14-equality-constrained-minimization/index.html": 'id="kkt-nonsingularity"',
    TOPICS / "15-interior-point-methods/index.html": 'id="primal-dual-clinic"',
    TOPICS / "16-stochastic-online-optimization/index.html": 'id="oracle-and-reporting"',
}
for p, anchor in required_enrichment.items():
    if anchor not in text(p):
        fail(f"late-lecture depth regression: {anchor} missing from {p.relative_to(ROOT)}")

circle = text(TOPICS / "12-geometric-problems/widgets/js/best-fit-shape.js")
if "Gauss-Newton" not in circle or "x*x + y*y" not in circle:
    fail("circle-fit widget no longer exposes its geometric least-squares/Gauss-Newton implementation")

# --- Widget correctness, lifecycle, and dynamic accessibility --------------
# The lifecycle rules cover every widget surface, including the standalone .html
# widget labs whose script content is inline rather than a scanned .js file.
SCRIPT_RE = re.compile(r"<script\b(?P<attrs>[^>]*)>(?P<body>.*?)</script\s*>", re.S | re.I)
NON_JS_SCRIPT_RE = re.compile(r"""type\s*=\s*['"]?(?:application/(?:ld\+json|json)|text/(?:x-)?template)""", re.I)
RESULT_REGION_RE = re.compile(
    r"""class\s*=\s*['"][^'"]*\bwidget-output\b|id\s*=\s*['"][^'"]*-(?:display|result|status)['"]""", re.I
)
ACCESS_HINT_RE = re.compile(r"installWidgetAccessibility\(|aria-live", re.I)
A11Y_HELPER = ROOT / "static" / "js" / "widget-a11y.js"

def inline_scripts(html_text: str) -> list[str]:
    """Inline <script> bodies only; external src= and data/template blocks are skipped."""
    bodies: list[str] = []
    for match in SCRIPT_RE.finditer(html_text):
        attrs = match.group("attrs") or ""
        if re.search(r"\bsrc\s*=", attrs, re.I) or NON_JS_SCRIPT_RE.search(attrs):
            continue
        bodies.append(match.group("body"))
    return bodies

js_files = sorted(TOPICS.rglob("*.js"))
html_files = sorted(TOPICS.rglob("*.html"))
widget_sources: list[tuple[str, str, str]] = [
    (p.relative_to(ROOT).as_posix(), "js", text(p)) for p in js_files
]
inline_script_count = 0
for p in html_files:
    bodies = inline_scripts(text(p))
    inline_script_count += len(bodies)
    for body in bodies:
        widget_sources.append((p.relative_to(ROOT).as_posix(), "inline <script>", body))

lifecycle_rules = (
    ("Math.random", "unseeded Math.random in teaching widget"),
    ("new ResizeObserver", "unmanaged ResizeObserver in teaching widget"),
    ("requestAnimationFrame", "raw requestAnimationFrame in teaching widget"),
)
seen_lifecycle: set[tuple[str, str, str]] = set()
for rel, kind, source in widget_sources:
    for needle, label in lifecycle_rules:
        key = (rel, kind, label)
        if needle in source and key not in seen_lifecycle:
            seen_lifecycle.add(key)
            fail(f"{label}: {rel} ({kind})")

# The shared accessibility mechanism is asserted here, so the gate cannot silently
# lose aria-live, label binding, reduced-motion handling or managed observers.
# Per-widget adoption under topics/ is reported as counts: the migration is
# deliberately not a gate failure while widget files are being edited.
a11y_source = text(A11Y_HELPER)
a11y_contract = {
    "installWidgetAccessibility": "widget-a11y.js must export installWidgetAccessibility",
    'output.setAttribute("aria-live", "polite")': "dynamic result regions must receive aria-live=polite",
    'output.setAttribute("role", "status")': "dynamic result regions must receive role=status",
    "[id$='-display']": "the dynamic-region selector list must stay in place",
    'control.setAttribute("aria-label"': "missing control names must be filled",
    "prefersReducedMotion": "reduced-motion detection must exist",
    "motionDuration": "motion durations must collapse under reduced motion",
    "createManagedResizeObserver": "resize observers must be managed",
    "scheduleFrame": "animation frames must be managed",
    "keyboardNudge": "draggable handles need a keyboard path",
}
for needle, label in a11y_contract.items():
    if needle not in a11y_source:
        fail(f"widget accessibility contract: {label}")

result_region_sources = [
    (rel, kind, source) for rel, kind, source in widget_sources if RESULT_REGION_RE.search(source)
]
a11y_imports = [p for p in js_files if "widget-a11y" in text(p)]
a11y_calls = [p for p in js_files if "installWidgetAccessibility(" in text(p)]
for p in a11y_calls:
    if "widget-a11y" not in text(p):
        fail(
            "widget calls installWidgetAccessibility without loading widget-a11y: "
            + p.relative_to(ROOT).as_posix()
        )
regions_without_live = [
    f"{rel} ({kind})" for rel, kind, source in result_region_sources if not ACCESS_HINT_RE.search(source)
]
aria_live_authored = sum(source.count("aria-live") for _, _, source in widget_sources)
notes.append(
    f"widget-a11y adoption: {len(a11y_calls)} of {len(js_files)} widget scripts call "
    f"installWidgetAccessibility, {len(a11y_imports)} import the module, "
    f"{len(result_region_sources)} sources declare a dynamic result region, "
    f"{len(regions_without_live)} of those set neither aria-live nor the helper, "
    f"{aria_live_authored} authored aria-live attribute(s) across widget sources."
)
if regions_without_live:
    notes.append("dynamic regions without aria-live or installWidgetAccessibility: " + ", ".join(regions_without_live))

# Drag-only mathematical controls must expose a keyboard or exact-input alternative.
drag_files = [p for p in js_files if "d3.drag" in text(p)]
for p in drag_files:
    s = text(p)
    rel = p.relative_to(ROOT)
    has_keyboard = "keyboardNudge" in s
    has_exact_alt = (
        "constraint-a" in s and "constraint-b" in s and "constraint-c" in s
    ) or ("load-example-btn" in s and "keyboard-nudge-controls" in s)
    if not (has_keyboard or has_exact_alt):
        fail(f"drag-only mathematical control lacks keyboard/exact alternative: {rel}")

widget_contracts = {
    TOPICS / "10-approximation-fitting/widgets/js/least-squares-regularization.js": ["validation", "StandardScaler", "train"],
    TOPICS / "10-approximation-fitting/widgets/js/robust-regression.js": ["median", "inlier"],
    TOPICS / "10-approximation-fitting/widgets/js/sparse-recovery.js": ["fit_intercept=False", "support"],
    TOPICS / "11-statistical-estimation/widgets/js/classification-boundary.js": ["held-out", "validation"],
    TOPICS / "12-geometric-problems/widgets/js/rank-minimization.js": ["Soft-Impute-style"],
    TOPICS / "13-unconstrained-minimization/widgets/js/convergence-rate.js": ["Schematic"],
}
for p, needles in widget_contracts.items():
    s = text(p)
    for needle in needles:
        if needle not in s:
            fail(f"widget-contract regression: {needle!r} missing from {p.relative_to(ROOT)}")

# --- Media source-of-truth and provenance ----------------------------------
media = sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in MEDIA_EXTS)
hashes: dict[str, list[Path]] = {}
for p in media:
    hashes.setdefault(sha256(p), []).append(p)
dup_groups = [ps for ps in hashes.values() if len(ps) > 1]
if dup_groups:
    fail(f"exact media duplicates reappeared: {len(dup_groups)} duplicate hash groups")

prov_path = ROOT / "data" / "asset-provenance.csv"
with prov_path.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
prov = {row["path"]: row for row in rows}
for p in media:
    rel = p.relative_to(ROOT).as_posix()
    row = prov.get(rel)
    if not row:
        fail(f"media missing provenance record: {rel}")
        continue
    if row.get("sha256") != sha256(p):
        fail(f"stale provenance hash: {rel}")
    if not row.get("provenance_status") or not row.get("source_record"):
        fail(f"incomplete provenance record: {rel}")
    if row.get("provenance_status") != "project-generated":
        fail(f"non-project-generated media remains in release tree: {rel}")
    if not rel.startswith("static/assets/generated/"):
        fail(f"media escaped generated source-of-truth directory: {rel}")

media_rels = {p.relative_to(ROOT).as_posix() for p in media}
prov_rels = set(prov)
for extra in sorted(prov_rels - media_rels):
    fail(f"stale provenance row has no shipped media file: {extra}")

# All generated figures must be reproducible from their manifest, and every shipped SVG must be valid XML.
manifest = json.loads(text(ROOT / "data" / "generated-figures.json"))
items = manifest if isinstance(manifest, list) else manifest.get("figures", [])
if len(items) != 73:
    fail(f"expected exactly 73 generated teaching figures after legacy replacement; manifest has {len(items)}")
manifest_files = []
manifest_ids = []
for item in items:
    ident = item.get("id")
    raw = item.get("path") or item.get("output") or item.get("file")
    if not raw and ident:
        raw = f"static/assets/generated/{ident}.svg"
    if not raw:
        fail("generated-figure manifest row is missing both id and output path")
        continue
    manifest_files.append(Path(raw).as_posix())
    if ident is not None:
        manifest_ids.append(str(ident))
    refs = item.get("source_refs") or []
    if not refs:
        fail(f"generated figure has no source_refs: {raw}")
    for ref in refs:
        target = ROOT / ref
        if not target.exists():
            fail(f"generated figure source_ref does not exist: {raw} -> {ref}")
if len(manifest_files) != len(set(manifest_files)):
    fail("generated-figure manifest contains duplicate output paths")
if manifest_ids and len(manifest_ids) != len(set(manifest_ids)):
    fail("generated-figure manifest contains duplicate ids")
if set(manifest_files) != media_rels:
    missing = sorted(media_rels - set(manifest_files))
    extra = sorted(set(manifest_files) - media_rels)
    fail(f"generated-figure manifest/media mismatch: missing={missing[:4]} extra={extra[:4]}")
svg_files = sorted(ROOT.rglob("*.svg"))
for svg in svg_files:
    try:
        ET.parse(svg)
    except ET.ParseError as exc:
        fail(f"invalid SVG/XML: {svg.relative_to(ROOT)}: {exc}")

# --- Release-truth / editorial regressions ---------------------------------
license_text = text(ROOT / "LICENSE")
if "[Your Name]" in license_text:
    fail("LICENSE still contains a placeholder owner")

design = text(ROOT / "DESIGN.md")
for stale in ("Cobe", "Vanta", "100dvh", "Lecture 21"):
    if stale in design:
        fail(f"stale design architecture claim remains: {stale}")
if "Do not describe the Lite archive as fully offline" not in design:
    fail("DESIGN.md no longer states the Lite Pyodide/offline boundary")

corpus_paths = lectures + [ROOT / "README.md", ROOT / "DESIGN.md"]
corpus = "\n".join(text(p) for p in corpus_paths)
for pat in (
    r"zero.?to.?hero", r"gold standard", r"bridge the gap", r"sparking a revolution", r"explosive quadratic",
    r"\$1T\+", r"must memorize", r"\bmagic\b",
):
    if re.search(pat, corpus, re.I):
        fail(f"editorial regression: hype/stock phrase matches /{pat}/")

if not (ROOT / "references.html").exists():
    fail("primary-reference map is missing")
if 'href="references.html"' not in proofs:
    fail("proof compendium is not linked to the reference map")

# --- Final report -----------------------------------------------------------
summary = {
    "lectures": len(lectures),
    "proofs": len(blocks),
    "exercises": len(problems),
    "widgetJsFiles": len(js_files),
    "widgetHtmlFiles": len(html_files),
    "inlineWidgetScripts": inline_script_count,
    "dragWidgets": len(drag_files),
    "widgetA11yImports": len(a11y_imports),
    "widgetA11yCalls": len(a11y_calls),
    "dynamicResultRegions": len(result_region_sources),
    "dynamicResultRegionsWithoutLive": len(regions_without_live),
    "authoredAriaLiveAttributes": aria_live_authored,
    "exerciseHints": len(hint_blocks),
    "svgFiles": len(svg_files),
    "mediaFiles": len(media),
    "mediaDuplicateGroups": len(dup_groups),
    "notebooks": len(notebooks),
}

def report_notes() -> None:
    for note in notes:
        print(f"NOTE: {note}")

if errors:
    print("ACADEMIC CONTRACTS: FAIL")
    for msg in errors:
        print(f"- {msg}")
    report_notes()
    print(json.dumps(summary, indent=2))
    sys.exit(1)
print("ACADEMIC CONTRACTS: OK")
report_notes()
print(json.dumps(summary, indent=2))
print("Boundary: this is a static/source-level gate; rendered browser, screen-reader, and frame-rate QA remain separate evidence classes.")
