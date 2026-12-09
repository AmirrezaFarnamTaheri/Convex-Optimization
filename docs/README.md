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

- `verify_site.py`: local references/fragments plus page-shell language, main-landmark, image-alt, button-name, and source-level duplicate-ID checks. Ids assigned at run time (for example by `static/js/toc.js` or by markup cloned in a widget) are outside its reach; confirming those requires real-browser DOM inspection.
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
- `tools/add_learning_handoffs.py`: writes the retrieval/proof/application handoff and keeps one terminal order per lecture — content, then learning handoff, then site footer. An existing handoff is moved, never regenerated, so the run is idempotent; `--check` lists the pages whose terminal order would change.
- `tools/verify_academic_contracts.py`: assumptions/proof-depth/source routes, exercise contracts, known theorem corrections, SVG validity, generated-media provenance, release-truth checks, and these widget rules:
  - lifecycle — no unmanaged `requestAnimationFrame`/`ResizeObserver` and no unseeded `Math.random` in `topics/**/*.js` **or** in the inline `<script>` bodies of `topics/**/*.html` (the standalone `.html` widget labs are scanned too);
  - keyboard — a drag-only mathematical control needs `keyboardNudge` or a documented exact-input alternative;
  - accessibility — the shared helper `static/js/widget-a11y.js` must keep exporting `installWidgetAccessibility`, keep filling `aria-live="polite"`/`role="status"` on dynamic result regions, keep filling missing control names, and keep its reduced-motion, managed-observer and managed-frame helpers; a widget that calls the helper without loading the module fails.
  Per-widget adoption of that helper is reported, not enforced: the run prints `NOTE:` lines and `widgetA11y*`/`dynamicResultRegions*` summary keys (helper calls, imports, and sources whose result regions carry neither `aria-live` nor the helper). Promotion to a hard gate belongs with the per-lecture migration.

## Reader-facing cross-course surfaces

- `proofs.html`: 35 core proof chains with assumptions, proof-depth labels, and theorem-level reference routes.
- `references.html`: primary-source map for the proof compendium and advanced results.
- `problem-bank.html`: all 220 solved exercises with stable deep links and task-form tags.
- `case-studies.html`: five applied models with convexity boundaries kept explicit.
- `advanced-topics.html`: 24 advanced extensions.
- `syllabus.html`: course sequence.

See `docs/SETUP.md` for the release command matrix and browser-QA boundary. `docs/IMAGE_SOURCES.md` records the generated-media policy.

## Contributor and authoring standards

- `../AGENTS.md` and `../CLAUDE.md`: repository-wide instructions for coding agents.
- `EDITORIAL_STANDARDS.md`: prose, technical explanation, captions, and UI-copy review.
- `CURRICULUM.md`: the 17-lecture sequence and current course inventory.
- `NOTATION.md`: shared mathematical and algorithm notation.
- `PEDAGOGY.md`: proof, example, exercise, and widget teaching standards.
- `ASSESSMENT.md`: exercise-index schema and solution review.
- `WIDGETS.md`: interactive-lab architecture and accessibility contract.
- `PR_REVIEW_STATUS.md` and `EDITORIAL_REVIEW.md`: current integration and review records.
