---
id: toolchain
type: module-design
title: Deterministic generation and verification tooling
parent: architecture
status: draft
tags:
  - generation
  - verification
  - release-gate
  - provenance
---
# Maintenance map

The course content lives in `topics/`; the files below keep the generated indexes, figures, numerical contracts, and release metadata synchronized with it.

## Core maintenance tools

- `verify_site.py`: local references/fragments plus page-shell language, main-landmark, image-alt, button-name, and duplicate-ID checks.
- `tools/normalize_exercise_anchors.py`: stable exercise IDs used by the problem bank.
- `tools/normalize_exercise_hints.py`: checks/repairs hints so they expose a first move without disclosing the result.
- `tools/build_indices.py`: deterministic problem and diagram metadata.
- `tools/build_problem_bank.py`: problem-bank navigation by lecture and task form. It does not infer difficulty from exercise order.
- `tools/generate_figures.py`: source of truth for the 73 semantic SVG teaching figures.
- `tools/build_asset_provenance.py`: deterministic media hash/provenance ledger.
- `tools/audit_curriculum.py`: course census and structural coverage report.
- `tools/verify_modules.py`: ES-module resolution checks.
- `tools/verify_embedded_python.py`: Python embedded in Pyodide widgets.
- `tools/verify_python_snippets.py`: copyable lecture Python plus deterministic execution smoke tests.
- `tools/verify_numerical_invariants.py`: mathematical/numerical regression checks.
- `tools/verify_academic_contracts.py`: assumptions/proof-depth/source routes, exercise contracts, known theorem corrections, widget lifecycle/accessibility contracts, SVG validity, and release-truth checks.

## Reader-facing cross-course surfaces

- `proofs.html`: 35 core proof chains with assumptions, proof-depth labels, and theorem-level reference routes.
- `references.html`: primary-source map for the proof compendium and advanced results.
- `problem-bank.html`: all 220 solved exercises with stable deep links and task-form tags.
- `case-studies.html`: five applied models with convexity boundaries kept explicit.
- `advanced-topics.html`: 24 advanced extensions.
- `syllabus.html`: course sequence.

See `docs/SETUP.md` for the release command matrix and browser-QA boundary. `docs/IMAGE_SOURCES.md` records the generated-media policy.
