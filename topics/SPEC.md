---
id: lecture-chapters
type: module-design
status: draft
title: Lecture chapters — the canonical curriculum unit (page + co-located widgets)
parent: architecture
tags: [curriculum, lecture, widgets]
---

## Responsibility

A chapter is one numbered lecture directory under `topics/`: its `index.html` page plus its co-located
`widgets/` labs. The directory slug (`NN-topic-name`) is a stable public identifier — problem-bank deep
links, cross-chapter prerequisites, and the syllabus all resolve through it, so renaming a slug is an
amendment to the reference surfaces, not a local edit.

The chapter page owns the theory: definitions, theorem statements, proofs, worked examples, and solved
exercises, in the reading order fixed by `design-contract` §4. Widgets are the interactive companion to a
mechanism the page has already stated; they never become the only statement of a definition or the only
proof of a result.

Each chapter is self-contained for a reader who starts there, but it is not standalone: prerequisites are
declared in the summary, and forward connections are named rather than assumed.

## Boundary

Allowed dependencies: `shared-runtime` (stylesheet, `ui.js`, KaTeX, D3/Three modules, the Pyodide
manager), its own `widgets/`, images under `static/assets/generated/`, other chapters, and the
`reference-surfaces` pages.

Forbidden reaches:

- Generated metadata is read, never authored. Problem and diagram indices come from `toolchain`.
- A chapter does not host the canonical proof of a theorem that `proofs.html` already carries; it states
  the result and links. Conversely a proof entry does not restate a chapter's exposition.
- No chapter-local copy of shared tokens or page-shell behavior; those belong to `shared-runtime`.
- Exercise hints stay collapsed and limited to a non-answer first move; a recap box is collapsed by
  default and never sits inside an exercise or reveals a solution early (`design-contract` §3).

The one structural rule that recurs across all 17 chapters: an exercise's solution and its hint are
independently revealable, and the stable exercise anchors that `problem-bank.html` links to are produced
by `toolchain`, not hand-maintained here.

Sub-modules within a chapter are the page and its widget set. The page → widget edge is one-way: a widget
is loaded by its page and reads nothing back into it.
