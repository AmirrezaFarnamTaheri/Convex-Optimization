# Master curriculum correction and release plan

## Goal

Ship one coherent convex-optimization course whose mathematics, proofs, practice, figures, widgets, and release claims are mutually consistent and guarded by executable checks.

## Implemented curriculum contract

- [x] Keep one 17-lecture sequence, numbered 00 through 16.
- [x] Inventory notebooks explicitly; the project contains zero `.ipynb` files.
- [x] Maintain 35 core proof chains with assumptions, proof-depth labels, and theorem-level reference routes.
- [x] Keep all 220 exercises deep-linkable and solved.
- [x] Classify exercises by task form rather than deriving fake difficulty from position.
- [x] Keep hints collapsed and limited to a non-answer first move.
- [x] Give every lecture a proof/retrieval/application/assumption-breaking/next-topic handoff.
- [x] Cover the 24 advanced-gap topics without duplicating the core lectures.
- [x] Keep the five applied case studies explicit about their convexity boundary.

## Mathematical correction contract

- [x] State domains, rank/closedness/attainment/regularity conditions where they carry a theorem.
- [x] Replace blanket inverse formulas with solves or pseudoinverse/range conditions where singularity is allowed.
- [x] Separate subgradient sensitivity statements from differentiability claims.
- [x] Distinguish objective/model convexity from computational-complexity claims.
- [x] Guard the repaired TLS, Huber, circle-fit, hyperplane restriction, penalty-curvature, projection, and barrier identities with numerical/static regressions.
- [x] Expand proof entries whose previous version skipped the step that established the theorem.

## Teaching-visual and widget contract

- [x] Generate all shipped teaching media from project source; no provenance-unknown media remains in the release tree.
- [x] Use object-specific figure grammars rather than a single generic polygon/cone template.
- [x] Parse every SVG during verification and render-review new figure families before acceptance.
- [x] Report mathematical invariants/diagnostics in widgets rather than relying on motion alone.
- [x] Distinguish held-out evaluation from training fit where generalization is the lesson.
- [x] Label schematic trajectories and illustrative algorithms honestly.
- [x] Provide keyboard or exact-input alternatives for essential drag interactions.
- [x] Manage resize/animation lifecycles and honor reduced motion.

## Editorial and information-architecture contract

- [x] Use theorem/proof/solution/hint boxes when the box changes learner behavior; keep ordinary exposition in normal flow.
- [x] Remove answer-leading recap blocks from exercises.
- [x] Remove hype and stock teaching phrases that do not add a mechanism, condition, example, or consequence.
- [x] Deepen thin late lectures through missing mechanisms/assumptions rather than matching word counts.
- [x] Keep `proofs.html`, `references.html`, `problem-bank.html`, `case-studies.html`, and `advanced-topics.html` synchronized with the lectures.

## Deterministic release gates

- [x] `python verify_site.py`
- [x] `python tools/normalize_exercise_anchors.py --check`
- [x] `python tools/normalize_exercise_hints.py --check`
- [x] `python tools/generate_figures.py --check`
- [x] `python tools/build_indices.py --check`
- [x] `python tools/build_problem_bank.py --check`
- [x] `python tools/audit_curriculum.py --check`
- [x] `python tools/build_asset_provenance.py --check`
- [x] `python tools/verify_modules.py`
- [x] `python tools/verify_embedded_python.py`
- [x] `python tools/verify_numerical_invariants.py`
- [x] `python tools/verify_python_snippets.py`
- [x] `python -W error::SyntaxWarning tools/verify_academic_contracts.py`
- [x] JavaScript syntax check over `topics` and `static/js`.
- [x] Python compilation check over maintenance tools and `verify_site.py`.
- [ ] Real-browser render/interaction QA on an unrestricted browser host if the current execution environment blocks local navigation.

## Definition of done

The source release is ready when every deterministic gate passes from a clean extraction of the exact ZIP; all media has project-owned source; known mathematical corrections have regression anchors; generated indexes/figures/provenance show no drift; no task-created caches, zero-byte placeholders, unsafe archive paths, duplicate media, or unresolved local references remain; and the report states any browser-only verification boundary instead of inferring a pass.
