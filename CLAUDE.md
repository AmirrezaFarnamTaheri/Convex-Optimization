# Contributor and agent instructions

This repository is a static, browser-delivered convex optimization course. Keep changes mathematically correct, readable, accessible, and verifiable from the source tree.

## Source of truth

Read the relevant documents before changing a surface:

- `SPEC.md` defines the course goal, scope, non-goals, and claims that must not be overstated.
- `DESIGN.md` defines the existing visual system, page structure, figure rules, widget behavior, and accessibility requirements.
- `docs/SETUP.md` defines local development and release checks.
- `docs/EDITORIAL_STANDARDS.md` governs prose review and editing.
- `docs/CURRICULUM.md`, `docs/NOTATION.md`, `docs/PEDAGOGY.md`, `docs/ASSESSMENT.md`, and `docs/WIDGETS.md` define the teaching and authoring contracts.
- `docs/AUDIT_REPORT.md` and `docs/REVIEW_00-09.md` are evidence records. Treat their measurements as dated snapshots, not guarantees about later revisions.

When documents conflict, prefer current executable source and `SPEC.md` for product truth, `DESIGN.md` for the established visual system, and `docs/SETUP.md` for the release process. Update the affected documentation in the same change.

## Repository facts

- The course has 17 lecture pages, `topics/00` through `topics/16`.
- The current index contains 220 exercises. Their source is the lecture HTML, not a hand-maintained copy.
- The cross-course surfaces include a 35-entry proof compendium, problem bank, references, advanced topics, five case studies, syllabus, and course index.
- The teaching-figure generator owns 73 semantic SVG figures.
- The audited widget inventory records 45 ES modules, nine standalone HTML widgets, and three shared batch pages. Recheck these counts before changing inventory documentation.
- This is a static site with no application build step or server-side application. Serve it locally with `python -m http.server 8000`.
- Shared CSS and JavaScript live under `static/`. Lecture-local widgets live under `topics/<slug>/widgets/`.
- Most modules are mounted by explicit inline ES-module imports in their lecture pages. Lecture 09 also contains standalone HTML widgets. `static/js/widgets-loader.js` is not the standard mounting path; do not add dependencies on it without first changing and testing the architecture.
- Libraries are vendored under `static/lib/`. The current stylesheet also imports hosted fonts, and the Lite Pyodide setup may fetch the pinned runtime and packages from a CDN. Do not describe the site or Lite archive as fully offline unless those dependencies have been verified locally.

## Before editing

1. Read the complete target section and enough surrounding material to understand its role, assumptions, links, and notation.
2. Check the current implementation and its generator. Never edit generated output when the source generator or source data is the correct place to make the change.
3. Identify the facts that must remain fixed: equations, assumptions, symbols, citations, IDs, filenames, URLs, widget contracts, and accessibility behavior.
4. Decide whether the change is content, mathematical reasoning, code behavior, visual design, or a combination. Use the relevant review path below.
5. Keep the patch focused. Do not turn a local correction into an unrelated rewrite.

## Mathematical and pedagogical quality

- State domains, dimensions, rank conditions, positivity, feasibility, regularity, attainment, and other hypotheses wherever a result needs them.
- Use the course convention in `docs/NOTATION.md`: vectors are columns, gradients are columns, minimization is the default, inequality constraints use (f_i(x)\le 0), inequality multipliers are nonnegative, and equality multipliers are free.
- Check every transformation for equivalence, including sign changes, scaling, domain restrictions, and boundary cases.
- Distinguish a convex model from a tractable algorithm, a numerical result from a proof, and a sufficient condition from a necessary one.
- Preserve structured lists for axioms, definitions, cases, algorithms, comparisons, and sequential derivations. Use prose where it explains relationships better. Do not convert lists to paragraphs merely to make a page look more literary.
- Every exercise needs a stable anchor and a complete, independently checked solution. A generated index flag detects a solution marker; it does not certify the mathematics.
- Add a worked example or counterexample when it resolves a real learning obstacle. Do not add an analogy, callout, or widget for decoration.

## Prose and editorial review

Follow `docs/EDITORIAL_STANDARDS.md`. Preserve the technical register and the author's useful wording. Remove filler, unsupported claims, repeated explanations, canned transitions, faux significance, and generic promotional language when they weaken the passage. Do not replace precise terminology with casual synonyms or force a conversational tone into mathematical exposition.

Review the whole paragraph or section before editing. Delete before rewriting. Keep meaningful uncertainty and qualifications. Do not invent examples, sources, benchmarks, claims, or mathematical facts. Do not assign an AI-authorship probability.

## Design and accessibility

Follow `DESIGN.md`. Extend the existing visual system instead of introducing a new one for a single component.

- Treat lecture pages as sustained reading surfaces. Keep long derivations in document flow; reserve boxes for proofs, theorems, worked examples, solutions, warnings, and interactive labs.
- Use a clear heading hierarchy, readable line length, restrained surfaces, consistent spacing, and semantic mathematical color.
- Color must not be the only way to distinguish mathematical states.
- Every control needs an accessible name, visible keyboard focus, a keyboard or exact-input alternative for essential dragging, and a meaningful disabled state.
- Respect reduced-motion preferences. Dynamic results need an appropriate live announcement.
- Check narrow viewports and local overflow. Do not claim browser, screen-reader, WebGL, contrast, or performance results without running the corresponding test.

## Engineering workflow

For behavior changes, use test-driven development:

1. Add or update a regression test that fails for the reported behavior.
2. Make the smallest implementation change that makes it pass.
3. Run the targeted test, then the relevant repository gates.
4. Refactor only while the tests remain green.

For content-only changes, run the source, link, index, and academic-contract checks that cover the edited files. For math changes, add or update a numerical invariant or a worked check when the claim can be tested numerically.

Run the commands in `docs/SETUP.md` before a release. At minimum, HTML changes require `python verify_site.py`; changes to exercises, figures, modules, numerical examples, or academic claims require their corresponding checks. Run `node --check` on touched JavaScript and compile Python files when Python code changes.

Do not report tests as passed unless they were actually run. Record unavailable browser or assistive-technology checks as unverified.

## Pull requests and integration

- Review the diff against the current `main`, not only against the PR author's description.
- Treat old branches as source material when they are far behind `main`; do not merge them if doing so would restore audited defects or delete newer content.
- Resolve conflicts by preserving current audited behavior and porting only independently useful changes.
- Keep generated files synchronized with their generators.
- Use small, reviewable commits and describe what was verified, what remains unverified, and any source limitations.
- Never claim a PR is merged until GitHub confirms the merge.
