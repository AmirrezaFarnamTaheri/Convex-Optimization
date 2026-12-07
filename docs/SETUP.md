# Local setup and release checks

The course is a static site. Python runs the maintenance and numerical checks; Node performs JavaScript syntax checks.

## Serve the site

From the repository root:

```bash
python -m http.server 8000
```

Open `http://localhost:8000/`. Use HTTP for browser QA because `file://` changes module and fetch behavior.

## Lite archive and optional offline Pyodide runtime

The Lite archive contains the Pyodide loader and package manager, not the complete runtime and package cache. A widget may use the pinned Pyodide CDN when its local runtime is absent.

Populate a local runtime with:

```bash
python tools/download_assets.py --pyodide
```

Refresh the pinned web libraries with:

```bash
python tools/download_assets.py --web --force
```

The downloader rewrites OrbitControls to the repository-local Three.js module path after download so a refresh cannot reintroduce a bare module import.

## Deterministic source gates

Run these from the repository root:

```bash
python verify_site.py
python tools/normalize_exercise_anchors.py --check
python tools/normalize_exercise_hints.py --check
python tools/generate_figures.py --check
python tools/build_indices.py --check
python tools/build_problem_bank.py --check
python tools/audit_curriculum.py --check
python tools/build_asset_provenance.py --check
python tools/verify_modules.py
python tools/verify_embedded_python.py
python tools/verify_numerical_invariants.py
python tools/verify_python_snippets.py
python -W error::SyntaxWarning tools/verify_academic_contracts.py
```

Then check source syntax:

```bash
find topics static/js -name '*.js' -print0 | xargs -0 -n1 node --check
python -m compileall -q tools verify_site.py
```

The gates have different jobs. `verify_site.py` checks local links/fragments and page-shell accessibility invariants. `verify_academic_contracts.py` guards theorem assumptions/proof metadata, exercise staging, known mathematical corrections, generated-media provenance, widget lifecycle rules, and keyboard alternatives. `verify_numerical_invariants.py` checks numerical counterexamples and identities that syntax cannot validate. `verify_python_snippets.py` runs the copyable lecture examples on deterministic smoke problems.

The solver tournament is optional because installed solver backends are host-dependent:

```bash
python tools/benchmark_solvers.py --size 40
```

## Browser QA

Static checks cannot prove rendered layout, WebGL behavior, screen-reader output, browser console cleanliness, or frame rate. On an unrestricted workstation, test representative lecture and standalone-widget routes in current Chrome or Firefox. Exercise pointer and keyboard paths, reduced-motion mode, light/dark rendering, Pyodide load/failure states, and the 320, 375, 414, and 768 px widths. Inspect the console and network panel while doing so.
