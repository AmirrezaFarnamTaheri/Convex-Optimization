## Convex Optimization — Interactive Lecture Notes

This repository is a static, browser-based convex optimization course with 17 lectures, a 35-result proof compendium, a 220-problem bank, applied case studies, generated mathematical figures, and interactive D3/Three.js/Pyodide labs.

The source tree separates the main roles:

- `topics/*/index.html`: lecture chapters and solved exercises.
- `topics/*/widgets/`: interactive mathematical labs.
- `static/`: shared styles, UI code, libraries, and media.
- `proofs.html`, `problem-bank.html`, `references.html`: proof, practice, and source-reference spines.
- `tools/`: deterministic generation, indexing, numerical regression, and release checks.

### Verification and provenance boundary

The repository includes deterministic checks for source references, page-shell accessibility, module resolution, embedded Python syntax, copy-runnable Python examples, numerical invariants, generated-figure drift, exercise indexing, media duplication, and academic contracts. Those checks are listed below and in `docs/SETUP.md`. Real-browser rendering, WebGL behavior, assistive-technology behavior, and frame-rate claims require browser evidence and are not inferred from static source checks.

The Lite archive includes the Pyodide loader, but the full Pyodide runtime and Python packages may be fetched from the pinned CDN unless they have been downloaded with `python tools/download_assets.py --pyodide`. All 73 shipped teaching-media files are deterministic project-generated SVGs; their hashes and source records are tracked in `data/asset-provenance.csv` and `docs/IMAGE_SOURCES.md`.

---

## Course structure (high-level)

### Part I: Mathematical Foundations
* **Lecture 00: Linear Algebra Basics**
  * **Core Concepts**: Notation, Subspaces, and the Four Fundamental Spaces.
  * **Algebraic Invariants**: Determinant, Trace, and Eigenvalues (including spectral mapping).
  * **Geometry**: Inner Products, Norms, Angles, and Orthogonality.
  * **Matrices**: Positive Semidefinite (PSD) Matrices and their properties.
  * **Optimization Tools**: Projections onto Subspaces/Affine Sets and the Method of Least Squares.

* **Lecture 01: Linear Algebra Advanced**
  * **Factorizations**: The QR Decomposition and its applications.
  * **Spectral Theory**: The Singular Value Decomposition (SVD) and its geometric interpretation.
  * **Inversion**: The Moore-Penrose Pseudoinverse and Condition Number analysis.

### Part II: Introduction to Optimization
* **Lecture 02: Introduction to Convex Optimization**
  * **Definitions**: Formal definition of optimization problems and convexity.
  * **The Fundamental Theorem**: Proof that local optima are global in convex problems.
  * **Problem Families**: The hierarchy of convex problems (LP $\subset$ QP $\subset$ SOCP $\subset$ SDP).
  * **Modeling**: The "Loss + Regularizer" paradigm and Standard Form transformations.
  * **DCP**: Introduction to Disciplined Convex Programming rules.

### Part III: Convex Sets
* **Lecture 03: Convex Sets & Geometry**
  * **Basics**: Affine and Convex sets, hulls, and combinations.
  * **Canonical Sets**: Hyperplanes, Halfspaces, Polyhedra, and Norm Balls.
  * **Operations**: Intersection, Affine functions, Perspective functions, and Linear-Fractional transformations.
  * **Topology**: Interior, Closure, Relative Interior, and Boundary definitions.

* **Lecture 04: Cones & Separation Theorems**
  * **Theorems**: Separating and Supporting Hyperplane theorems.
  * **Conic Geometry**: Proper cones, Generalized Inequalities, and Dual Cones.
  * **Applications**: Theorems of Alternatives (Farkas' Lemma).

### Part IV: Convex Functions
* **Lecture 05: Convex Functions Basics**
  * **Definitions**: Convexity, Concavity, and Strict/Strong convexity.
  * **Characterizations**: Epigraphs, First-Order (Gradient), and Second-Order (Hessian) conditions.
  * **Operations**: Pointwise maximum, composition rules, and minimization.
  * **Examples**: Verification of convexity for common functions.

* **Lecture 06: Convex Functions Advanced**
  * **Conjugacy**: The Fenchel Conjugate and its geometric interpretation.
  * **Quasiconvexity**: Definitions, sublevel sets, and properties.
  * **Log-Concavity**: Log-concave and Log-convex functions, integration properties.

### Part V: Standard Problems & Duality
* **Lecture 07: Standard Convex Problems**
  * **Linear Programming (LP)**: Diet problem, Transportation, Chebyshev center.
  * **Quadratic Programming (QP)**: Portfolio optimization, LASSO, Support Vector Machines.
  * **Reformulations**: Converting piecewise linear and norm minimization problems to standard forms.

* **Lecture 08: Conic Optimization**
  * **SOCP**: Second-Order Cone Programming and Robust Least Squares.
  * **SDP**: Semidefinite Programming, Matrix Norm Minimization, and MAX-CUT relaxation.
  * **Quasiconvex Optimization**: Bisection methods for fractional programming.

* **Lecture 09: Duality Theory**
  * **The Lagrangian**: Primal and Dual variables, the Dual Function.
  * **The Dual Problem**: Weak and Strong Duality, Slater's Condition.
  * **Optimality**: KKT Conditions (Stationarity, Primal/Dual Feasibility, Complementary Slackness).
  * **Sensitivity**: Interpretation of dual variables as shadow prices.
  * **Generalized Inequalities**: Duality for conic problems (SOCP/SDP).

### Part VI: Applications & Algorithms
* **Lecture 10: Approximation & Fitting**
  * **Approximation**: Least Squares, weighted least squares, and matrix approximation.
  * **Regularization**: Ridge regression, LASSO (L1), and Elastic Net for preventing overfitting.
  * **Robustness**: Robust regression using Huber loss and L1-norm minimization.
  * **Applications**: Total variation denoising and basis pursuit for sparse signal recovery.

* **Lecture 11: Statistical Estimation & ML**
  * **Estimation**: Maximum Likelihood Estimation (MLE) and MAP estimation.
  * **Classification**: Logistic regression, Support Vector Machines (SVM), and margin maximization.
  * **Hypothesis Testing**: Neyman-Pearson lemma and minimax tests.
  * **Experiment Design**: Optimal experiment design (A-optimal, D-optimal, E-optimal).

* **Lecture 12: Geometric Problems**
  * **Centers**: Chebyshev center (largest inscribed ball) and Analytic center.
  * **Ellipsoids**: Minimum Volume Enclosing Ellipsoid (MVEE) and Maximum Volume Inscribed Ellipsoid.
  * **Classification**: Linear discrimination and separating hyperplanes.
  * **Placement**: Fermat-Weber problem and facility location.

* **Lecture 13: Unconstrained Minimization**
  * **Gradient Descent**: Algorithm, step size selection (backtracking, exact), and convergence analysis.
  * **Newton's Method**: Second-order information, quadratic convergence, and affine invariance.
  * **Quasi-Newton**: BFGS and L-BFGS methods for approximating the Hessian.
  * **Conditioning**: The impact of condition number on convergence rates.

* **Lecture 14: Equality-Constrained Minimization**
  * **KKT Systems**: Solving KKT systems via block elimination.
  * **Newton Methods**: Equality-constrained Newton's method with feasible start.
  * **Infeasible Start**: Newton's method with infeasible start (primal-dual updates).
  * **Elimination**: Reducing equality-constrained problems to unconstrained ones via null-space bases.

* **Lecture 15: Interior-Point Methods**
  * **Barrier Method**: Log-barrier functions, the Central Path, and the barrier parameter $t$.
  * **Algorithm**: Outer loop (centering step) vs. Inner loop (Newton step).
  * **Complexity**: For a short-step path-following method with a $\nu$-self-concordant barrier, the iteration bound scales as $O(\sqrt{\nu}\log(1/\epsilon))$; the barrier parameter, neighborhood, and accuracy definition must be stated with the bound.
  * **Conic Extension**: Extension to generalized inequalities (SOCP, SDP barriers).

* **Lecture 16: Stochastic & Online Convex Optimization**
  * **Stochastic Approximation**: Projected SGD, averaged iterates, and convergence under unbiased noisy gradients.
  * **Variance**: Mini-batch variance reduction and the optimization/compute tradeoff.
  * **Online Learning**: External regret, projected online gradient descent, and the $O(\sqrt{T})$ regret bound.
  * **Adaptive Geometry**: AdaGrad, FTRL, Bregman divergences, and mirror descent.

---

## Run locally

Browsers block module imports and some fetch calls when opening pages via `file://`.
Run a local server:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Reference and practice surfaces

- [`proofs.html`](proofs.html): 35 core theorem/proof chains with explicit assumptions and proof-depth labels.
- [`references.html`](references.html): primary-source spine and proof-compendium reference map.
- [`problem-bank.html`](problem-bank.html): navigation over all indexed exercises by lecture and task form; it does not infer difficulty from exercise position.
- [`advanced-topics.html`](advanced-topics.html): 24 advanced topics from SOS/Lasserre through distributed ADMM and robust optimization.
- [`case-studies.html`](case-studies.html): five case studies with explicit convexity boundaries and model-class corrections.
- [`plan/MASTER_CURRICULUM_PLAN.md`](plan/MASTER_CURRICULUM_PLAN.md): reconciled implementation plan.
- [`docs/AUDIT_REPORT.md`](docs/AUDIT_REPORT.md): audit findings, repairs, and verification boundary.

## Quality checks

Run the deterministic project gates from the repository root:

```bash
python verify_site.py
python tools/normalize_exercise_anchors.py --check
python tools/normalize_exercise_hints.py --check
python tools/generate_figures.py --check
python tools/build_indices.py --check
python tools/build_problem_bank.py --check
python tools/audit_curriculum.py --check
python tools/build_asset_provenance.py --check
python tools/verify_modules.py
python tools/verify_embedded_python.py
python tools/verify_numerical_invariants.py
python tools/verify_python_snippets.py
python tools/verify_academic_contracts.py
```

For source syntax checks:

```bash
find topics static/js -name '*.js' -print0 | xargs -0 -n1 node --check
python -m compileall -q tools verify_site.py
```

`verify_site.py` also enforces one `<main>` landmark, a non-empty document language, image `alt` attributes, accessible button names, and unique IDs across every shipped page. `tools/verify_python_snippets.py` compiles the lecture Python fences and runs deterministic optimization smoke tests.

`python tools/benchmark_solvers.py` is an optional host-capability benchmark; unavailable backends are reported rather than treated as course failures. See [`docs/SETUP.md`](docs/SETUP.md) for the optional fully-offline Pyodide runtime and browser QA procedure.

## Contributing

Read [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) before making changes. The course's prose, teaching, notation, assessment, widget, and visual standards are in `docs/EDITORIAL_STANDARDS.md`, `docs/PEDAGOGY.md`, `docs/NOTATION.md`, `docs/ASSESSMENT.md`, `docs/WIDGETS.md`, and `DESIGN.md`.

## License and sources

See `LICENSE` for the repository license. Mathematical source routes used by the proof compendium are listed in `references.html`. All shipped visual media is generated from project source; `docs/IMAGE_SOURCES.md` describes the media record.
