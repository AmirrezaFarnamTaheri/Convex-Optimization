# Course curriculum

## Purpose and scope

The site teaches convex optimization through 17 lecture chapters, numbered 00–16. It starts with the linear-algebra prerequisites, develops convex sets, functions, standard and conic models, and duality, then applies the theory to estimation, geometry, deterministic algorithms, interior-point methods, and stochastic or online optimization.

The course is a static site. Lecture HTML is the canonical instructional content; the cross-course pages index and extend it. See `SPEC.md` for scope and non-goals, `DESIGN.md` for the reading and interaction model, and `docs/SETUP.md` for the verification process.

## Lecture sequence

| Lecture | Chapter | Main job |
|---:|---|---|
| 00 | Linear Algebra Basics | Establish vector and matrix notation, subspaces, inner products, norms, projections, PSD matrices, and least squares. |
| 01 | Linear Algebra Advanced | Develop eigenvalue methods, induced norms, QR, SVD, pseudoinverses, conditioning, and regularization. |
| 02 | Introduction: What Makes a Problem Convex? | Define convex optimization, explain local-to-global optimality, classify problem families, and introduce modeling transformations and DCP. |
| 03 | Convex Sets: Geometry | Develop affine and convex sets, canonical sets, convexity-preserving operations, and topological assumptions. |
| 04 | Convex Sets: Cones and Separation | Develop proper cones, generalized inequalities, dual cones, separation, supporting hyperplanes, and Farkas' lemma. |
| 05 | Convex Functions: Basics | Define convexity and develop epigraphs, standard atoms, composition rules, and first- and second-order tests. |
| 06 | Convex Functions: Advanced Topics | Cover subgradients, smoothness, strong convexity, conjugates, quasiconvexity, and log-concavity. |
| 07 | Convex Optimization Problems: Standard Forms | Formulate standard convex problems and study LP, QP, linear-fractional programming, and geometric programming. |
| 08 | Convex Optimization Problems: Conic Programming | Develop SOCP, SDP, LMIs, exponential cones, quasiconvex optimization, and disciplined convex programming. |
| 09 | Duality | Derive the Lagrangian and dual function, weak and strong duality, KKT conditions, sensitivity, and conic duality. |
| 10 | Applications I: Approximation & Fitting | Apply least squares, regularization, robust fitting, sparse recovery, matrix approximation, and proximal methods. |
| 11 | Applications II: Statistical Estimation & Machine Learning | Formulate likelihood, logistic regression, SVM, MAP, and experiment-design problems. |
| 12 | Applications III: Geometric Problems | Model projections, extremal ellipsoids, centering, classification, separation, and geometric fitting. |
| 13 | Algorithms I: Unconstrained Minimization | Study optimality conditions, gradient and steepest descent, Newton's method, convergence, and self-concordance. |
| 14 | Algorithms II: Equality-Constrained Minimization | Derive KKT systems, null-space and range-space methods, and feasible or infeasible-start Newton steps. |
| 15 | Algorithms III: Interior-Point Methods | Develop logarithmic barriers, the central path, complexity, primal-dual methods, and feasibility certificates. |
| 16 | Stochastic & Online Convex Optimization | Study stochastic gradients, mini-batching, AdaGrad, online regret, FTRL, mirror descent, and variance reduction. |

The order reflects the prerequisite structure: linear algebra supports the geometry and calculus; set and function theory support modeling; duality combines the earlier results; applications and algorithms then reuse that foundation.

## Cross-course learning surfaces

- `proofs.html` contains 35 proof entries with assumptions, proof-depth labels, and reference routes.
- `problem-bank.html` indexes 220 exercises with stable links into the lecture pages; the source index detects a solution marker for each entry, while mathematical correctness remains a review responsibility.
- `references.html` maps course results to external sources.
- `advanced-topics.html` contains 24 extensions beyond the main lecture sequence.
- `case-studies.html` contains five applied models and states their convexity boundaries.
- `syllabus.html` and `index.html` provide the reading sequence and course map.

The figure source of truth is `tools/generate_figures.py` plus `data/generated-figures.json`. The current audit records 73 generated SVG teaching figures. The widget inventory in `docs/AUDIT_REPORT.md` records 45 ES modules, nine standalone HTML widgets, and three shared batch pages. These are repository measurements, so refresh them from source before changing the counts.

## Exercise inventory

The current `data/problems-index.json` uses schema version 4 and indexes 220 exercises across all 17 lectures. The counts by lecture are:

| Lecture | Exercises | Lecture | Exercises |
|---:|---:|---:|---:|
| 00 | 21 | 09 | 17 |
| 01 | 12 | 10 | 5 |
| 02 | 8 | 11 | 5 |
| 03 | 21 | 12 | 5 |
| 04 | 17 | 13 | 15 |
| 05 | 11 | 14 | 5 |
| 06 | 32 | 15 | 5 |
| 07 | 12 | 16 | 9 |
| 08 | 20 | **Total** | **220** |

The index currently classifies task form as `proof/derivation`, `formulation`, `computation`, `conceptual`, or `mixed`. These labels are generated from the question text by heuristics. They describe the apparent task form, not the intrinsic difficulty or quality of an exercise. The `solutionIncluded` field detects a solution marker in the corresponding HTML segment; it does not verify mathematical correctness or completeness.

The current task-form distribution is 128 proof/derivation, 27 formulation, 20 computation, 13 conceptual, and 32 mixed. This distribution is a census, not a target quota. The smaller banks in L10–L12 and L14–L15 are visible gaps for future assessment work; add exercises where they address a learning objective, not to satisfy an arbitrary count.

## Maintenance rules

- Lecture pages own their explanations, proofs, examples, and exercises.
- The problem index and problem-bank page are generated. Change lecture content first, then run `python tools/build_indices.py` and `python tools/build_problem_bank.py`.
- A change to the learning objectives, prerequisites, sequence, or scope must be reflected here and in `syllabus.html` where relevant.
- A new external theorem or nontrivial claim needs a source in `references.html`.
- A new figure must depict the object named by its title and include accessible title and description text.
- A new widget must expose a mathematical state, an input that changes it, and an output that lets the learner check the result.

## Evidence and limits

The inventory above reflects the current repository snapshot reviewed on 2026-12-09. It does not certify that every lecture is pedagogically complete, that every solution has been independently re-derived, or that every visual has passed a current browser review. Use `docs/AUDIT_REPORT.md` and `docs/REVIEW_00-09.md` for the evidence and limitations recorded by the audit passes.
