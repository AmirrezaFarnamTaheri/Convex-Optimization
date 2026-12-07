---
id: reference-surfaces
type: module-design
status: draft
title: Cross-course reference surfaces
parent: architecture
tags: [proofs, problem-bank, references, case-studies]
---

## Responsibility

The root-level pages that carry the course *around* the lecture sequence:

- `proofs.html` — the proof compendium: the canonical home for a theorem's proof, its assumptions, its
  proof-depth label, and its route into `references.html`.
- `problem-bank.html` — navigation over every solved exercise, deep-linked into the chapters by stable
  exercise anchors.
- `references.html` — the primary-source spine: the single home for external citations and the
  proof-to-source map.
- `advanced-topics.html` — extensions beyond the core sequence, deliberately not duplicating it.
- `case-studies.html` — applied models, each stating its own convexity boundary.
- `index.html` / `syllabus.html` — the course map and the reading sequence.

## Boundary

These pages index and cite; they do not teach a chapter's material a second time. A result that a lecture
already derives is linked, not restated, and a proof that lives here is not copied into the chapter that
uses it.

`problem-bank.html` and the metadata behind it are generated from `data/problems-index.json` by
`toolchain`; the page is a rendering of the index, so a hand-edited entry drifts and is caught by the
index-drift gate rather than being preserved. The same applies to any surface with a generator.

Case studies are where the course is most likely to overclaim: a case study must name the point at which
its model stops being convex, and must not present a non-convex formulation as if a solver handled it
exactly.
