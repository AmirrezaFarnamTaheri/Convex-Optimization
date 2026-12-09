---
id: shared-runtime
type: module-design
status: draft
title: Shared page runtime and design system
parent: architecture
tags: [css, ui, accessibility, vendored-libs]
---

## Responsibility

Own everything that repeats across pages: design tokens, themes and layout, page-shell behavior (table of
contents, heading disclosure, settings), math rendering, widget lifecycle and accessibility helpers, the
shared Pyodide runtime manager, and the vendored libraries.

`static/css/convex-unified.css` is the single source of design tokens, including the mathematical color
semantics (`design-contract` §2). `static/js/widget-a11y.js` is the single place keyboard nudging,
reduced-motion handling, and dynamic labelling live.

## Boundary

Allowed dependencies: vendored libraries under `static/lib/`. Nothing in this module imports from
`topics/`.

Forbidden reaches:

- No course content. No theorem statement, exercise, or lecture prose lives here; if a page needs a
  shared *explanation*, the chapter owns the explanation and this module owns only the mechanism.
- No second source of tokens. A page or widget that hard-codes a palette, spacing scale, or transition
  duration outside the shared stylesheet and `shared/styles/widget-theme.css` has escaped the design
  contract.
- No second Pyodide runtime. Widgets request the shared manager; they do not construct their own.
- No unmanaged long-lived loops. Animation goes through the managed `ResizeObserver` and animation-frame
  helpers, and `prefers-reduced-motion: reduce` collapses transitions while keeping a manual teaching
  path (`design-contract` §6).

`static/lib/` is pinned and treated as read-only. Because every page's import map and every widget's
module resolution point at these exact paths, replacing or upgrading a vendored library is a
cross-module change, not a local dependency bump — `tools/verify_modules.py` is the gate that notices a
break.
