---
id: design-contract
type: architecture-design
title: UI and teaching-visual design contract
parent: course-goal
status: draft
tags:
  - design-system
  - typography
  - figures
  - widgets
  - accessibility
---
# Convex Optimization UI and Teaching-Visual Design Contract

This file describes the design system that the repository actually uses. It is a maintenance contract for long-form lecture pages, mathematical figures, and interactive widgets; it is not a catalogue of planned libraries.

## 1. Product shape

The site is a scrolling technical course, not a slide deck. Each lecture may contain long derivations, examples, exercises, figures, and widgets. Content should therefore optimize for sustained reading rather than forced one-viewport frames.

Core surfaces:

- `topics/*/index.html`: lecture chapters.
- `proofs.html`: compact proof/reference spine.
- `problem-bank.html`: exercise navigation by task form.
- `advanced-topics.html`: concise extensions beyond the core sequence.
- `case-studies.html`: applied formulations and convexity boundaries.
- `static/css/convex-unified.css`: shared tokens, layout, typography, themes, and interaction states.
- `static/js/ui.js`: disclosure, section navigation, settings, and shared page behavior.
- `static/js/widget-a11y.js`: widget lifecycle, reduced-motion behavior, dynamic labeling, and keyboard interaction helpers.

## 2. Visual thesis

The visual system should feel like a technical notebook with a precise dark-mode interface: restrained surfaces, explicit mathematical color semantics, and diagrams whose geometry carries the explanation.

The default palette comes from `convex-unified.css`:

- Primary blue: primal objects, ordinary iterates, and neutral mathematical structure.
- Emerald: feasible/optimal states and successful checks.
- Magenta/violet: dual variables, conjugate objects, or a second mathematical system when blue alone is ambiguous.
- Amber: warnings, boundaries, or quantities that need attention.
- Red/coral: infeasible states and failed invariants.
- Slate neutrals: axes, grids, secondary text, and non-semantic chrome.

Color must never be the only carrier of meaning. Pair it with labels, line styles, markers, symbols, or position.

## 3. Typography and reading density

- `Inter` is the primary interface/body family when the hosted font is available, with system fallbacks.
- `Crimson Pro` and `Playfair Display` are optional editorial families already exposed by the stylesheet; use them sparingly.
- `JetBrains Mono` is reserved for code, matrices, coordinates, and numerical output.
- Mathematical notation is rendered with KaTeX where the page uses TeX source.
- Body prose should aim for a measure of roughly 65–75 characters per line and a line height near 1.5–1.6; aligned derivations, wide tables, and code may need more width.
- Keep labels and data in the interface font. Reserve the mono family for code and numerical output; do not use technical-looking type as decoration.
- Long derivations belong in normal document flow. Avoid turning each paragraph into a card or callout.

A box must change how the learner uses the content. Appropriate boxes include theorem statements, proofs, solutions, hints, warnings, and interactive labs. Ordinary exposition should remain ordinary prose.

General recap material uses `<details class="recap-box collapsible-recap">` and remains collapsed by default. Recap content must not sit inside an exercise or reveal a solution before the learner attempts it.

## 4. Page hierarchy

A lecture follows this hierarchy:

1. Lecture title and learning scope.
2. Concept sections with a small number of meaningful subsections.
3. Worked examples placed immediately after the mechanism they exercise.
4. Exercises whose solution and hint remain independently revealable.
5. A learning handoff linking to proof review, retrieval practice, application, assumption-breaking, and the next lecture.

`section-card` is a navigation/grouping primitive, not a reason to subdivide every few paragraphs. Heading depth should correspond to conceptual depth.

## 5. Mathematical figures

The generator in `tools/generate_figures.py` owns the 73 lightweight SVG teaching figures listed in `data/generated-figures.json`. Generated figures must satisfy all of the following:

- The drawing encodes the mathematical object named by the title. A generic polygon or cone is not an acceptable substitute for a spectrahedron, PSD slice, four-subspace decomposition, eigenframe, or epigraph.
- Text inside the figure names the invariant or geometric relation needed to interpret it.
- Each figure has one primary mathematical object or relation. Supporting labels, axes, and annotations should explain that object without competing for attention.
- Check the figure at thumbnail size and in grayscale. The main relation must remain legible, and line styles or markers must distinguish states when color is unavailable.
- Keep labels near their objects and avoid collisions, accidental tangencies, and decorative geometry that does not encode mathematics.
- The SVG contains `<title>` and `<desc>` for non-visual access; long prose descriptions should not be printed as tiny footer text.
- The repository stores one byte-identical copy of each media asset. Exact-duplicate history from the supplied archive remains in `data/media-dedup-manifest.json`.
- Figures remain legible at normal lecture width and in light/dark contexts supported by their page.
- The release tree contains only project-generated teaching media. Any future external asset requires an explicit source/creator/license record before inclusion.

## 6. Interactive widgets

A widget must expose a mathematical state, an action that changes it, and an output that lets the learner verify what changed.

### Input

- Pointer dragging may be used for geometry, but every essential drag operation needs a keyboard or exact-input alternative.
- Shared D3 draggable handles use `keyboardNudge()` from `static/js/widget-a11y.js` where appropriate.
- Construction widgets that do not map naturally to a draggable point must provide an equivalent exact control; the polyhedron lab, for example, accepts numeric `a`, `b`, and `c` for `a x + b y <= c`.
- Controls require accessible names. Native labels are preferred; the dynamic accessibility helper fills only missing labels.

### Output

- Dynamic status/result regions use `aria-live="polite"` when an update matters to a non-visual learner.
- Numerical displays should report the invariant that validates the picture: residual, feasibility, distance, margin, objective value, held-out error, complementarity, or another task-specific quantity.
- Schematic trajectories must say that they are schematic. Simulations must distinguish training/fitted data from held-out or validation data when generalization is the lesson.

### Motion and lifecycle

- `prefers-reduced-motion: reduce` disables autonomous animation and collapses transition durations to zero while preserving a static/manual teaching path.
- Topic widgets use managed `ResizeObserver` and animation-frame helpers rather than unmanaged loops.
- Three.js scenes dispose geometries, materials, controls, and renderers on `pagehide`; pixel ratio is capped at 2.
- New widgets must not introduce raw long-lived `requestAnimationFrame` loops or unmanaged observers.

## 7. Control states and focus

Every interactive control must have a usable default, hover treatment when a pointing device exists, a visible `:focus-visible` state, active feedback, and a distinct disabled state. Error styling applies when a control can be invalid. Loading/busy styling applies only to operations that are genuinely asynchronous; do not invent decorative states solely to satisfy a fixed count.

Focus order follows DOM/task order. Heading disclosures in `static/js/ui.js` are keyboard-operable and expose `aria-expanded`/`aria-controls`.

## 8. Responsive behavior

The supported content should remain usable at 320, 375, 414, 768 px and ordinary desktop widths. The contract is reflow, not viewport locking:

- No page-wide horizontal scrolling caused by content.
- Wide tables/code may use a local overflow container.
- Widget canvases/SVGs scale to their container and preserve readable controls beneath or above them.
- Touch targets should remain usable without requiring pixel-precise dragging.

Source checks cannot prove rendered responsiveness; browser screenshots and interaction checks remain a separate release gate when a browser environment is available.

## 9. Accessibility boundary

`verify_site.py` enforces page-shell invariants: document language, one `<main>`, image alternative text, named buttons, unique IDs, and local references. Widget accessibility is a second layer and is checked by `tools/verify_academic_contracts.py` plus real-browser keyboard/DOM review when available.

Static validation does not by itself establish WCAG conformance. The release record must state whether real browser assistive-technology testing was available.

## 10. Source and distribution truth

- Generated SVG source of truth: `tools/generate_figures.py` + `data/generated-figures.json`.
- Exercise/problem-bank source of truth: lecture HTML + `tools/build_indices.py` / `tools/build_problem_bank.py`.
- The Lite archive includes the Pyodide loader but may fetch the pinned runtime/packages unless `python tools/download_assets.py --pyodide` has populated the full local runtime. Do not describe the Lite archive as fully offline.
- No design document may mark an unmeasured runtime property, frame rate, browser behavior, or accessibility outcome as completed merely because source code contains the intended mechanism.

## 11. Release checks

The source-level release gate is documented in `docs/SETUP.md`. At minimum it includes site/reference validation, generated-figure drift, problem-index drift, curriculum census, module resolution, embedded-Python compilation, numerical invariant regressions, executable lecture snippets, academic-contract checks, JavaScript syntax, and Python compilation.

Real-browser QA remains additional evidence. It should cover representative lecture pages, keyboard operation of dynamic widgets, console/network errors, reduced motion, and narrow viewports before making rendered-UI claims.


## 12. Editorial and interface copy

Lecture and interface copy follows `docs/EDITORIAL_STANDARDS.md`. Preserve the mathematical register and the author's useful explanations. Remove unsupported claims, repeated conclusions, generic promotional language, and decorative callouts when they add no teaching value. Keep lists and tables when they help students compare assumptions, cases, definitions, or algorithm steps. Do not rewrite technical prose into conversational copy or convert structured material into paragraphs for stylistic uniformity.

## 13. Visual review and sign-off

A visual change is not verified by its CSS diff alone. When a browser is available, review a representative lecture and the homepage at desktop and narrow mobile widths, in each supported theme that the change affects. Check heading hierarchy, reading measure, equation overflow, table behavior, figure labels, keyboard focus, contrast, reduced motion, and interactive states. Inspect the actual rendered page before approving visual work.

Use one bounded inspection round, fix the defects it exposes, and perform one confirmation round. Do not continue polishing without a specific defect or user requirement. If browser inspection is unavailable, state that rendered behavior remains unverified. Check body and placeholder contrast at 4.5:1 or better and large text at 3:1 or better. Inspect the thumbnail and grayscale hierarchy for diagrams, and check focus visibility, reduced motion, and overflow at narrow widths. Avoid nested card scaffolds, decorative gradients/glass, and motion without a teaching or interaction purpose.