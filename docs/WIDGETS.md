# Interactive widget standards

## Current architecture

Lecture pages use a mix of ES modules and standalone HTML labs. The current audit records 45 lecture widget modules, nine standalone HTML widgets, and three shared batch pages. Treat these numbers as a snapshot and recheck the tree before updating the inventory.

- ES modules live under `topics/<lecture-slug>/widgets/js/` and are mounted by explicit module imports in their lecture pages.
- Standalone labs live with their lecture and may be embedded by iframe where that is the established pattern.
- Shared browser code lives under `static/js/`.
- `static/js/widgets-loader.js` is not the standard mount mechanism. Do not make a new widget depend on it without changing the documented architecture and testing the result.

The lecture HTML and widget source are canonical. Generated indices and the problem-bank page are not alternate sources of widget metadata.

## A widget must teach

Before building a widget, write down the question it answers. Use interaction when it reveals a trajectory, parameter sensitivity, degeneracy, a high-dimensional object, or a counterexample that is hard to understand from a static figure.

A widget should expose:

- the mathematical state or model;
- the input that changes the state;
- an output that lets the learner check the effect;
- the invariant or quantity that makes the output interpretable.

If a static diagram explains the same idea just as well, use the diagram.

## Interaction and accessibility

- Label controls with the same symbols and names used in the adjacent math.
- Give every control an accessible name and a visible focus state.
- Essential dragging needs a keyboard or exact-input alternative.
- Dynamic outputs need an appropriate `aria-live` or status announcement.
- Respect `prefers-reduced-motion`; preserve a useful static or manual path.
- Disable or explain controls when their assumptions are not met.
- Handle degenerate inputs, boundary values, resize, and cleanup.
- Do not use unseeded randomness for a result that should be reproducible.
- Do not let a widget claim convergence, feasibility, or optimality without checking the corresponding residual or condition.

## Implementation constraints

- Use the repository's vendored libraries and shared design tokens.
- Prefer managed animation-frame and resize helpers from the shared accessibility/lifecycle code.
- Dispose WebGL geometries, materials, controls, and renderers when the widget is removed or the page unloads.
- Cap pixel ratio and avoid work that scales needlessly with device pixel density.
- Keep code local to the lecture unless multiple widgets genuinely share the same behavior.
- Do not add a dependency, CDN import, or new framework for a one-off visualization.

## Verification

Run the module, embedded-Python, academic-contract, and JavaScript syntax checks listed in `docs/SETUP.md`. Then use a real browser when available to inspect rendering, keyboard operation, reduced motion, console errors, resizing, and narrow viewports.

Source checks cannot establish screen-reader delivery, sustained frame rate, WebGL behavior on real hardware, or visual contrast in every rendered theme. Mark those checks unverified unless they were actually performed.
