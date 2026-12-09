---
id: course-goal
type: goal-and-requirements
status: draft
title: "Convex Optimization — Interactive Lecture Notes: goal, scope, non-goals"
tags: [convex-optimization, static-site, curriculum, teaching]
---

## Goal

Teach convex optimization as a self-contained, browser-delivered course: 17 numbered lecture chapters
(00–16) that carry a reader from linear-algebra prerequisites through convex sets and functions, standard
and conic problem classes, and duality, into algorithms — backed by a proof compendium, a solved-exercise
bank, applied case studies, and interactive labs.

The deliverable is a static site with no build step and no server-side code. A learner starts a local
static server and reads. Every mathematical claim, figure, exercise, and widget is meant to survive
inspection of its own source.

## Who it is for

Confirmed by the user: ordinary course use. *Unconfirmed (inferred from `README.md`, `DESIGN.md`, and the
lecture prose):* upper-undergraduate and beginning-graduate readers who already accept proof-based
mathematics and want a Boyd-style curriculum with runnable code and interactive geometry, plus
instructors who assign single chapters.

## Requirements

1. **Curriculum completeness.** One sequence of lectures numbered 00–16, each with stated prerequisites,
   learning objectives, worked examples placed after the mechanism they exercise, solved exercises, and a
   handoff to proof review, retrieval practice, application, assumption-breaking, and the next lecture
   (see `design-contract` §4).
2. **Mathematical honesty.** State domains, rank/closedness/attainment/regularity conditions wherever a
   theorem depends on them. Prefer solves or pseudoinverse/range conditions over blanket inverse
   formulas where singularity is permitted. Keep subgradient sensitivity claims separate from
   differentiability claims, and keep a model's convexity separate from its computational complexity.
3. **Every claim is checkable.** A proof carries its assumptions and a proof-depth label. Exercises are
   deep-linkable and solved, and their hints give a first move without disclosing the result. A figure
   encodes the object its title names. A widget exposes a state, an action, and an output that verifies
   what changed.
4. **Verification is executable, not asserted.** Deterministic source gates (see `toolchain`) cover
   references and fragments, page shells, module resolution, embedded Python, copyable snippets,
   numerical invariants, generated-output drift, curriculum census, and academic contracts. Properties a
   static check cannot establish — layout, WebGL, assistive-technology behavior, frame rate — are
   reported as unverified rather than claimed (`design-contract` §10, `architecture` "Verification
   boundary").
5. **Accessibility is a contract, not a post-pass.** One `<main>`, a document language, image alternative
   text, named controls, unique IDs, keyboard or exact-input equivalents for essential drag operations,
   reduced-motion paths, and live regions for dynamic results (`design-contract` §6–§9).
6. **Provenance.** One byte-identical copy of each media asset. Generated figures have a source script.
   External media is in scope, but only with an explicit source/creator/license record before inclusion;
   project-generated SVG remains the default (`design-contract` §5, `docs/IMAGE_SOURCES.md`).

## Non-goals

- Non-convex optimization as a taught method: global optimization, branch-and-bound, local-solver
  heuristics, and relaxation hierarchies beyond what a lecture needs to explain where convexity ends.
- Jupyter notebooks. The repository deliberately holds zero `.ipynb` files; lecture HTML is canonical.
- A solver or numerical linear-algebra library of its own. The course models problems and demonstrates
  them in Pyodide or host Python; it does not ship a competitive solver.
- Accounts, server-side personalization, and grading infrastructure.

## Claims that must never be overstated

- The Lite archive ships the Pyodide loader but may fetch the pinned runtime and packages from a CDN. It
  is not "fully offline" unless `tools/download_assets.py --pyodide` has populated the runtime.
- The presence of an accessibility or performance mechanism in source is not evidence of the outcome. The
  release record states whether real-browser assistive-technology testing was available.
- Exercise difficulty is a task-form classification. It is never inferred from an exercise's position.
