# Review: Lectures 00–09 — proofreading, mathematics, pedagogy, editorial, structure, visual

Scope: `topics/00` … `topics/09` (the first ten lectures), their widgets, and every figure they embed.
Method: eight independent reviewers, one per module (01+02 and 04+08 paired), each reading its module
end-to-end plus its widget source and figure source, cross-checked against `DESIGN.md` (the design
contract), `SPEC.md` and `REFERENCE-SURFACES.md`. Every BLOCKER below was independently re-verified by
the integrator (line number re-read, number re-computed, or asset geometry compared) before inclusion.

All 13 deterministic project gates pass on this tree (`verify_site.py`, figure/index drift, module
resolution, embedded Python, numerical invariants, academic contracts). Everything below is what those
gates cannot see.

## Repair status

Every blocker in §1 and every item in §2, §3, §4.3, §5 and §6.1–6.2 is repaired, and the tree passes all
13 gates plus `node --check` on all 45 widget scripts. Specifically:

- **Correctness:** all 51 blockers fixed and re-verified in source.
- **Controls:** `createSelect` hardened to the documented contract (both broken call sites now work); the
  axes-wiping selector, the `det ≥ 0` PSD test, the frozen-canvas reduced-motion path, the no-op Pause and
  all missing `<iframe>` titles are fixed.
- **Accessibility:** `installWidgetAccessibility` is wired into every widget that can call it, live regions
  are authored where the helper cannot reach, and the gate now asserts this instead of trusting it.
- **Visuals:** the generator emits **73 drawings for 73 titles** (was 54); every `<desc>` is plain-language
  invariant text with no TeX and no `Figure N:` prefix; the hardcoded white frames are gone; the dead
  `--color-*` family (206 references with zero fallbacks) is defined in all eight themes.
- **Hints:** every hint is now a problem-specific first move. Lectures 00/01 gained the 33 missing hints;
  lecture 03 went from 1 distinct text to 21/21 distinct. All 171 hints satisfy the 45-word contract.
- **Structure:** duplicate section numbers, duplicate figure embeds, footer-before-handoff ordering (now
  enforced by `tools/add_learning_handoffs.py`), dead glossary links and `Duration: 90 min` claims are fixed.

**§6.3 and §6.7 are also repaired** (second and third passes):

- **Consolidation.** Identical long sentences shared between lectures fell **22 → 3**, and no new duplicate
  was introduced. The three survivors are legitimate template text: one learning-handoff sentence, one
  handoff "Prove it" line, and one deliberate shared note explaining the `(3.22)`-style exercise numbers.
  Concretely, 09 stopped re-deriving 04's Normal Cone / Supporting Hyperplane theorem and 06's conjugacy;
  09 kept one LP-dual derivation instead of four; 00 and 01 became a ramp (00 owns the algebra, 01 states
  only what QR/SVD/pseudoinverse need); 06 single-homed the LSE conjugate, the shifting lemma and four
  duplicated solutions; 08 single-homed its robust-ellipsoidal derivation, its Schur atom and its SOCP→SDP
  proof.
- **De-slop.** Across 00–09: `insight` boxes **139 → 27**, `intuition-box` 19 → 6, `interpretation-box`
  11 → 3, `proof-box` 179 → 149, `theorem-box` 92 → 84, and `h4` **989 → 546** (the remainder are box
  labels and the per-exercise `Solution` headings). Lecture 05 alone went 160 → 135 boxes with its
  "Completion of the Trifecta" front matter cut to three sentences, and lecture 08 went 92 → 66.
- **Content added where the review found it missing.** Lecture 07 had zero worked numbers and zero tables;
  it now has eleven solved instances with real values and a data-table comparing the atoms. Lecture 08's
  exponential cone and quasiconvexity/bisection now appear in its objectives, handoff and summary, its
  bisection has a bracket, a tolerance and an iteration count, and its "Big Three Cones" became "The Four
  Standard Cones" with the note that `K_exp` is not self-dual. Lecture 01 now proves Eckart–Young in both
  norms with the missing rank-`k` step and completes the Householder factorization.

## Verification actually performed (third pass)

An earlier revision of this document claimed two things could not be checked. Both were wrong, and both are
now done.

**Real-browser QA.** A headless Chrome harness (Playwright driving the installed browser over a local static
server) loaded 8 representative pages — the course map, lectures 00/05/07/09, `proofs.html`,
`problem-bank.html` and one widget page — at 320/375/414/768/1280 px, asserting live-DOM invariants. It found
**three defects invisible to every source-level gate**, all now fixed:

1. **Duplicate `id` values on four lectures.** `static/js/toc.js` copied each `.section-card` id onto its own
   `<h2>`, so `#section-1` … `#section-8` each existed twice in the live DOM. `verify_site.py`'s duplicate-id
   rule reads source HTML and cannot see it. Fixed by deriving a distinct `-h` id.
2. **Duplicate `id` values on every multi-widget page.** Every widget injected the same `id="plot-container"` /
   `id="output-container"`, so lecture 00 (two widgets) had both twice — a WCAG 4.1.1 failure. Fixed by moving
   those mount points onto their existing classes.
3. **`<rect width="-60">`, and one page rendering no math at all.** Three lecture-05 widgets drew while their
   container reported width 0 (hidden at load), producing invalid negative SVG geometry; and
   `tools/build_problem_bank.py` emitted `math-renderer.js` without ever including KaTeX, so the problem bank's
   22 inline formulas rendered as raw `$…$`. Both fixed at the source — a zero-size guard, and the KaTeX
   script/auto-render/CSS tags in the generator.

After those fixes the harness confirms: no horizontal overflow at any of the five widths on any page
(DESIGN.md §8 reflow holds); exactly one `<main>` and a document language everywhere; no image without `alt`;
no KaTeX error; no untitled `<iframe>`; **zero console errors** (excluding navigation-abort noise) and zero
uncaught page errors. Keyboard: focusing a widget's range input and pressing ArrowRight changed its value
(`1` → `1.01`) with a visible focus outline and an associated label. Reduced motion: with
`prefers-reduced-motion: reduce` the computed `transition-duration` and `animation-duration` collapse to
`1e-06s`.

**External citations.** Network access exists, so the flagged claims were checked against primary sources
instead of left as guesses:

| claim | verdict |
|---|---|
| Goemans–Williamson ratio `0.87856` | **confirmed** — expected approximation ratio `0.87856 − ε` |
| Karmarkar's algorithm, 1984 | **confirmed** |
| Boyd exercise `4.14` = matrix ∞-norm approximation | **confirmed** — matches module 07's `(4.14)` exactly |
| Boyd exercise `4.16` = minimum-fuel optimal control | **confirmed** — matches module 07's `(4.16)` exactly |
| Boyd `3.22` = composition rules (the `−log(−log Σe^{aᵀx+b})`, `−√(uv−xᵀx)`, p-norm barrier family) | **confirmed** |
| Boyd `3.23` = perspective of a function | **confirmed** |
| Boyd `3.35` = support function calculus | **confirmed** |
| Boyd `3.36` = derive the conjugates | **confirmed** |
| Boyd `3.47` / `3.48` = log-concavity characterisations | **confirmed** |
| module 09's "`(Problem 5.6)`" on P9.12 | **wrong, removed** — Boyd §5.6 is "Perturbation and sensitivity analysis", which the same page cites as such elsewhere |
| ECOS supports the exponential cone | **confirmed** from the official README (`K_e`) |
| Boyd exercise `4.7` = "Convex-concave fractional problems" | **confirmed** — matches module 07's `(4.7)` |
| Boyd exercise `4.5` = "Equivalent convex problems" | **wrong, fixed** — module 07 cited it for the Huber penalty; now cites §6.1.2, where Boyd introduces it |
| Boyd exercise `4.2` = "Consider the optimization problem" | **wrong, removed** — module 07 cited it for the log-barrier existence problem |

The chapter-4 exercise list was extracted from the book text itself (keeping the last occurrence of each
number, since the table of contents precedes the body), so these are no longer guesses. Still blocked: the
Bertsekas and Rockafellar chapter pairings in `references.html` — the publisher hosts return 403/404, and
`athenasc.com` refuses TLS from this machine (`SEC_E_ILLEGAL_MESSAGE`). That pairing remains unverified.

## Instrumented a11y, WebGL and frame-timing results

A fourth harness drove Chrome through the DevTools Protocol rather than just the DOM:

- **Accessibility tree** (`Accessibility.getFullAXTree`) over the course map, lectures 00/05/09,
  `proofs.html` and `problem-bank.html`: **zero interactive controls without an accessible name** (buttons,
  links, sliders, selects, tabs, text inputs). Every `<img>` carries a real `alt` — 0 missing and 0 empty
  across all four content pages checked directly. Live regions exist at runtime (`aria-live="polite"` +
  `role="status"`: 4 on lecture 05, 2 on lecture 00). KaTeX is correctly hidden from AT: all **1968**
  `.katex-html` wrappers on lecture 05 carry `aria-hidden="true"` with a MathML span alongside, so screen
  readers get the markup, not the visual layer.
- Two real defects surfaced and were fixed in this pass: **221 decorative Feather icon `<svg>`s were exposed
  as unnamed images** per lecture page (`standaloneSvg: 224`, `standaloneSvgNamed: 3`), and each lecture's
  sidebar `<h2>Table of Contents</h2>` preceded the page `<h1>` while its `<nav>` had no accessible name,
  producing a `1->3` heading skip in document order.
- **WebGL actually renders.** The Three.js scenes were checked by drawing their canvas into a 2D context and
  sampling pixels: lecture 00's 798×499 canvas has 938 distinct colours, lecture 08's 788×400 has 104, and
  both canvases hold a live WebGL context. A blank or failed context would show one colour.
- **Frame timing** over 105 sampled frames on lecture 13: mean 16.67 ms, p95 16.8 ms, worst 16.8 ms — a
  locked 60 fps with no dropped frames. This was measured in headless Chrome on SwiftShader software
  rasterisation, so it is a *lower* bound for a real GPU machine, and it is a timing measurement of an idle
  page's animation loop rather than a sustained-interaction profile.

**Contrast — fixed, and where it is still only partly measured.** The first numeric pass found body links at
**3.98:1** (blue-500 on the dark surface) and, once the light theme was actually exercised, the
learning-handoff panel at **1.01:1** — invisible text — because `.handoff-grid` used
`var(--surface-2, #111827)` and `--surface-2` does not exist, so it always fell back to a hardcoded dark panel
while the light theme switched the text colour. Both are fixed at the token level: a scoped `--link-inline`
(#60a5fa dark, 5.76:1; #2563eb light/paper, 5.17:1), `--bg-surface-2` in place of the phantom token, and
slate-600 / warm-gray-600 for the light and paper muted text, which measured 4.34:1. Re-measured with colours
normalised through a 2D canvas (so `oklab()` and `color-mix()` resolve instead of being regex-guessed):
**dark 0 failures and paper 0 failures** across 1053, 306 and 1289 text nodes per page.

**The light theme is not fully verified, and this document does not claim it is.** Chrome's canvas API
returns an unresolved `oklab(...)` string for elements painted with `color-mix(...)` backgrounds (hint boxes,
the sticky header), so the instrument cannot compute their contrast at all; the rows it still reports there
are that artifact, not real colours. Finishing light-theme contrast needs a method that reads composited
pixels, or a dedicated per-theme audit. Real screen-reader delivery (voice, verbosity, spoken reading order),
sustained-interaction frame rates and true-hardware WebGL also remain unmeasured.


## Verdict

| module | blockers | high | overall | one line |
|---|---|---|---|---|
| 00 linear-algebra-basics | 8 | 11 | 2/5 | Derivations sound; review sheet carries a false biconditional; 4 widgets break the §6/§7 contract |
| 01 linear-algebra-advanced | 8 | 10 | 2/5 | Best passages in the course beside an abandoned proof, a wrong number, zero hints, 12 always-open solutions |
| 02 introduction | 14 | 12 | 2/5 | Real motivation, good local⇒global proof; tractability claims sloppy, 3 of 4 widgets misdescribed |
| 03 convex-sets-geometry | 14 | 17 | 2/5 | Spine right; false recession-cone claim, wrong `ri` hypothesis, 9 figures are 2 generic shapes |
| 04 convex-sets-cones | 4 | 12 | 3/5 | Farkas clean and single-form; separation placed after the algebra that needs it, stated without `ri` |
| 05 convex-functions-basics | 6 | 15 | 2/5 | Deep and mostly correct, but a boxed **false** inequality, a figure contradicting its caption, 158 boxes |
| 06 convex-functions-advanced | 10 | 15 | 2/5 | Conjugate algebra correct; three solutions ship visible deliberation; the one figure does not encode its title |
| 07 convex-problems-standard | 17 | 16 | 2/5 | Reformulations right in algebra, wrong in the details that matter; zero worked numbers, zero tables |
| 08 convex-problems-conic | 12 | 15 | 2/5 | Three of five exponential-cone encodings wrong or unbounded; solver-guide widget throws at init |
| 09 duality | 9 | 22 | 2/5 | 40+ duals recompute correctly, but the flagship proof is wrong twice and 0/9 widgets are compliant |

**102 blockers, 145 high-severity findings** across ten lectures.

---

## 1. Correctness blockers — fix first, they teach the wrong mathematics

Each is a single-line or single-block repair.

1. **`topics/05-convex-functions-basics/index.html:1406`** — boxed `x^p + y^p ≥ x + y` for `x,y ∈ [0,1]`,
   `p ≥ 1`. False: `x=y=0.5, p=2` gives `0.5 < 1`. The truth is `x^p + y^p ≤ x + y` (`x^p ≤ x` on
   `[0,1]`). Delete the box or flip the inequality and give the monotonicity argument.
2. **`topics/00-linear-algebra-basics/index.html:1831`** — review sheet: `M ⪰ 0 ⟺ D ≻ 0 and
   A − BD⁻¹Bᵀ ⪰ 0`. `M = diag(1,0)` is PSD with `D = 0`. Restate as `M ≻ 0 ⟺ D ≻ 0 and S ≻ 0`, plus
   `D ≻ 0 ⇒ (M ⪰ 0 ⟺ S ⪰ 0)`.
3. **`topics/07-convex-problems-standard/index.html:663, 668, 709, 2061`** — dual feasibility written
   `Aλ = 0`. With `A ∈ ℝ^{m×n}` and `λ ∈ ℝ^m` that expression is not defined; the constraint is
   `Aᵀλ = 0`. Zero occurrences of `A^\top \lambda` exist in the file.
4. **`topics/08-convex-problems-conic/index.html:690–698`** — log-sum-exp exponential-cone program:
   `min t` s.t. `Σuᵢ ≤ 1`, `(xᵢ,1,uᵢ) ∈ K_exp`. `t` appears in no constraint ⇒ **unbounded objective**.
   Correct form introduces the objective into the cone: `(xᵢ − t, 1, uᵢ) ∈ K_exp`.
5. **`topics/08-convex-problems-conic/index.html:683`** — `(1, xᵢ, e^{tᵢ/xᵢ}) ∈ K_exp` is neither
   conic nor affine; membership a reader checks gives `tᵢ ≥ 1 + xᵢ log xᵢ`, not `tᵢ ≥ xᵢ log(1/xᵢ)`.
   Same defect reintroduced at `:1574` (P8.15) and `:1603–1607` (P8.16).
6. **`topics/09-duality/index.html:1760`** — "Boundedness of 𝒜 implies μ ≥ 0, λ ⪰ 0": backwards. `𝒜` is
   *unbounded* in the `+u` and `+t` directions; the sign conditions follow from that upward-closedness.
   `proofs.html#proof-16` states it correctly.
7. **`topics/09-duality/index.html:1764`** — the Slater step drops the `λ = 0, ν ≠ 0` case, so no
   contradiction follows and `μ > 0` is unproven. The row-rank argument exists verbatim in
   `proofs.html#proof-16`.
8. **`topics/09-duality/index.html:1758`** — separates `(0,0,p*)` by the Supporting Hyperplane Theorem,
   but `p*` is an infimum and that point need not lie in `𝒜`. Separate at `q ∈ ∂(cl 𝒜)`.
9. **`topics/09-duality/index.html:418–432`** — Example 9.2 is presented as a nonconvex problem with a
   duality gap, but its primal is *infeasible* (`2x = 1` on `{0,1}`), so `p* = +∞` and the "gap" holds
   for any infeasible primal. It demonstrates feasibility failure, not the cost of nonconvexity. Replace
   with a finite-gap example and name which of {gap, nonattainment, nonconvexity} it isolates.
10. **`topics/03-convex-sets-geometry/index.html:924`** — "`ri` of an intersection is the intersection of
    relative interiors provided they overlap". Wrong hypothesis: `C₁=[0,1]×{0}`, `C₂={0}×[0,1]` overlap
    at the origin yet `ri C₁ ∩ ri C₂ = ∅`. Needs `ri C₁ ∩ ri C₂ ≠ ∅`.
11. **`topics/03-convex-sets-geometry/index.html:204`** — "`R_C` is always a closed convex cone". Closedness
    needs `C` closed: `C = {x₂>0} ∪ {0}` is convex with `R_C` not closed.
12. **`topics/03-convex-sets-geometry/index.html:957`** — "`x ∈ ri(dom f) ⇒ ∂f(x) ≠ ∅` (fails at boundary
    points!)": false — `f(x)=|x|` on `[-1,1]` has `∂f(1)={1}`. Cite a genuinely empty subdifferential.
13. **`topics/03-convex-sets-geometry/index.html:570`** — "unlike polyhedra, spectrahedra have smooth curved
    boundaries": a diagonal LMI is a polyhedron.
14. **`topics/06-convex-functions-advanced/index.html:435`** — "Since `C` is convex, `f*` is convex. This
    implies `f` is convex." Invalid: `f*` is convex for every `f` (§3.2 says so two pages earlier). The
    missing step is Fenchel–Moreau: `σ_C = (∏xᵢ)^{1/n} = f`, hence `f** = f`.
15. **`topics/06-convex-functions-advanced/index.html:1217–1225`** — P6.12(b) ships unedited model
    deliberation ("...is convex? No, that rule yields convexity. Wait, we want log f to be concave.") and
    then asserts the conclusion circularly. Delete the deliberation and give the convex-decreasing
    composition argument.
16. **`topics/06-convex-functions-advanced/index.html:696`** — "sum of two bell curves can have two humps"
    offered as a non-quasiconvex sum: a bell is quasiconcave, and a sum of two bells is unimodal. Use
    `min(|x|,1) + min(|x−3|,1)`.
17. **`topics/06-convex-functions-advanced/index.html:1681`** — P6.29 "prove `f*` differentiable for closed
    strictly convex `f`" is false (`f = eˣ` ⇒ `f*(y) = y log y − y`, not differentiable at 0). Restrict to
    `int(dom f*)` under essential smoothness.
18. **`topics/07-convex-problems-standard/index.html:768–803`** — minimum-fuel LP omits `x(0)=0`,
    `x(N)=x_des`, the range of `t`, and the dimension of `u`; as written the optimum is `u ≡ 0, p ≡ 0`, so
    the "LP formulation" is not equivalent to the stated control problem.
19. **`topics/07-convex-problems-standard/index.html:709`** — smoothed LSE dual omits `1/γ`, then `:711`
    claims increasing `γ` weakens the regularizer.
20. **`topics/07-convex-problems-standard/index.html:811`** — "this is a QP if `P ⪰ 0`" for a problem with
    `xᵀx ≤ 1`: it is a QCQP, as `:1102` itself says.
21. **`topics/07-convex-problems-standard/index.html:273`** — "Lagrange multipliers require equality
    constraints": contradicted by this page's own `λ ⪰ 0` duals.
22. **`topics/04-convex-sets-cones/index.html:262–266`** — table row `(K₁∩K₂)* = K₁*+K₂*` is wrong without
    closure and contradicts `:396` (`cl(ΣKᵢ*)`) and P4.11.
23. **`topics/04-convex-sets-cones/index.html:196`** — "scalarization with `w ≥ 0` produces Pareto optimal
    points": `w ≥ 0` gives weakly efficient points; `w > 0` is needed. Directly contradicts
    `topics/08:1414–1436`, which is correct.
24. **`topics/04-convex-sets-cones/index.html:441–449, 462`** — the only separation theorem stated is for
    disjoint closed/compact pairs, then §3.2 separates sets that *intersect at x*. The hypothesis actually
    used (disjoint relative interiors ⇒ proper separation) is never stated; "relative interior" does not
    appear in the module.
25. **`topics/04-convex-sets-cones/index.html:435, 519`** — "Any two disjoint convex sets can be separated"
    without interior/closedness hypotheses.
26. **`topics/08-convex-problems-conic/index.html:736`** — "`x³` on ℝ is not quasiconvex": `x³` is
    monotone, hence quasilinear.
27. **`topics/08-convex-problems-conic/index.html:888`** — "`exp(‖x‖)` is neither convex nor concave":
    it is convex (`exp` convex increasing, `‖·‖ ≥ 0`). The real cause is a DCP composition violation.
28. **`topics/08-convex-problems-conic/index.html:212`** — `(x − pᵢ, tᵢ) ∈ Q^{n+1}` reverses the cone
    coordinate order fixed at `:81`.
29. **`topics/08-convex-problems-conic/index.html:548`** — Goemans–Williamson 0.878 quoted with no
    condition (non-negative edge weights) and without saying which quantity the ratio bounds.
30. **`topics/02-introduction/index.html:496`** — "optimal solution always at a vertex if it exists":
    false for a polyhedron containing a line (`min x₁` s.t. `x₁+x₂=0`). Needs "pointed".
31. **`topics/02-introduction/index.html:425–428`** — "local search guaranteed to find the global optimum",
    "no dependence on initialization", "arbitrary precision in polynomial time": none hold without
    convergence, step-size and constraint-qualification hypotheses.
32. **`topics/02-introduction/index.html:597`** — SOC "self-dual (covered in Lecture 03)": Lecture 03 has
    one mention of self-dual, Lecture 04 has fifteen.
33. **`topics/02-introduction/index.html:1608–1611`** — the exercise map advertises P2.16–P2.31; the file
    and `data/problems-index.json` contain P2.1–P2.8.
34. **`topics/01-linear-algebra-advanced/index.html:669`** — `Qᵀb` second entry `4√(2/3) − 1/√6 ≈ 2.858`;
    correct value `(5/2)√(2/3) = 5√6/6 ≈ 2.0412`.
35. **`topics/01-linear-algebra-advanced/index.html:302–325`** — the pseudoinverse uniqueness "proof" says
    in its own text "This approach is circular" and then claims `Y = YAX` "by a symmetric argument"
    (symmetry gives `Y = XAY`).
36. **`topics/01-linear-algebra-advanced/index.html:341`** — "`A⁺b` is the solution of minimum Euclidean
    norm": for inconsistent `Ax=b` there is no solution; `A⁺b` is the min-norm least-squares solution.
37. **`widgets/js/reformulation-tool.js:131`** (07) — Huber split written `|rᵢ| = uᵢ + vᵢ`; equality with a
    convex function defines a non-convex set. Must be `≤`. The lecture gets this right at `:1047`.
38. **`widgets/js/reformulation-tool.js:505`** (07) — decision tree routes "contains `|·|`, max, **min** → LP";
    a minimum of convex functions is not convex.
39. **`widgets/js/operations-preserving.js` embedded at `topics/06:694`** — prints "Preserves Convexity (f is
    non-decreasing)" for outer `f = u²` labelled "Convex, Not Incr". A false claim rendered as output.
40. **`widgets/js/la_batch3.html` Schur mode** (01) — reports PSD whenever `det A > 1e-10`, applying the
    Schur criterion without `A ≻ 0`; with `a₁₁ = a₂₂ = −1` it prints green "PSD".
41. **`widgets/js/ellipsoid-explorer.js:180–195`** (03) — displays `P⁻¹` and labels it "Matrix P (Positive
    Definite)".

### 1b. Additional blockers from the module 06 / 09 detail pass

42. **`topics/09-duality/index.html:687`** — "finite only if `c = −ka` (`k ≥ 0`) **or if `a = 0`**": with
    `a = 0` the constraint is `0 ≤ β` and `inf cᵀx = −∞` whenever `c ≠ 0`. Needs "`a = 0` **and** `c = 0`".
43. **`topics/09-duality/index.html:587`** — SDP dual: "the Lagrangian term must vanish for the infimum to be
    finite" is reversed. `inf_{X⪰0} tr((C − ΣνᵢAᵢ)X)` is `0` if `C − ΣνᵢAᵢ ⪰ 0` and `−∞` otherwise, and the
    symmetry of `C, Aᵢ` is never stated.
44. **`topics/09-duality/index.html:1343` vs `1349`** — P9.11 declares `(b − Ax, t₁) ∈ 𝒬`, then writes the
    Lagrangian with `z₁ᵀ(Ax − b)` and concludes `max bᵀz₁`; the sign of the dual objective flips, and the note
    "inside the norm signs matter less" is false.
45. **`topics/09-duality/index.html:1525`** — "`X_sim` is strictly feasible": `X_sim = S⁻¹` gives
    `aᵢᵀS⁻¹aᵢ = 1` exactly, i.e. the candidate sits on the boundary.
46. **`topics/09-duality/index.html:951`** — cheat sheet "KKT Conditions (Convex + Slater ⟺ Optimal)": Slater
    is not needed for sufficiency (convexity + differentiability suffice), and differentiability is omitted.
47. **`topics/06-convex-functions-advanced/index.html:872` vs `353`** — the cheat sheet gives the `1/x`
    conjugate domain as `y < 0`; Ex 6.11 gives `(−∞,0]` with `f*(0) = 0`, which is correct.
48. **`topics/06-convex-functions-advanced/index.html:418`** — "the supremum is 0 (achieved at `x→0` or
    `x = 0`)": self-contradictory, and `x = 0 ∉ ℝⁿ₊₊`.
49. **`topics/06-convex-functions-advanced/index.html:744–748` vs `787`, `793`** — log-concavity is defined only
    for `f: ℝⁿ → ℝ₊₊`, but Ex 6.35/6.37/6.38 need `f ≥ 0` with the multiplicative 0-convention; the Wishart
    example also omits `k ≥ 0` and the standard `½` in `exp(−tr(Σ⁻¹X)/2)`.
50. **`topics/09-duality/index.html:916–932`** — §8 presents conic duality with no Slater-type condition, no
    derivation from the Lagrangian and no worked conic dual, then asserts "this unifies LP, SOCP and SDP" and
    stops. The chapter's own thesis is left unguarded in its last section.
51. **`topics/06`** — 12 exercise titles carry dangling `(3.10)`, `(3.22)`, `(3.47)`-style labels with no legend
    or anchor, and module 05 attaches `(3.22)`/`(3.23)` to *different* exercises. The `(4.x)`-style external
    numbering is used across `07`/`09` too and is defined nowhere in the course.

Also high but not repeated above: `09:441–444` states Slater as `fᵢ(x) < 0` for all `i` while restricting the
parenthetical to non-affine inequalities, and uses a domain `𝒟` defined nowhere; `09:438` calls a condition a
"Theorem"; `09:459` asserts KKT "if and only if" for a primal–dual triple under Slater, though necessity also
needs dual attainment and primal optimality to exist; `09:530` says the subgradient inequality "holds globally
for convex problems" when it holds without convexity; `09:444` claims `Ax = b` forces an empty interior
(false for `A = 0, b = 0`); `09:498` omits `αᵢ > 0` and `xᵢ > −αᵢ` from water-filling while P9.6 states them.
In `06`: `:355` advertises "Visualizing Scaling" and contains no figure; `:174` inserts the Hessian heat map in
§2.1 before §2.2 defines strong convexity; the Appendix sits between §7 and §8 (`:1766`); Learning Objective 2
("apply duality mappings") is never taught as a mechanism; and `09`'s `logsumexp_conjugate_widget` is module-06
material parked in a duality chapter.

## 2. Broken interactive components — functional defects, not polish

1. **`createSelect` arity mismatch, two modules.** The shared helper is
   `createSelect(parent, label, options)` (`static/js/modern-components.js`). Two widgets call it with five
   arguments and then call a non-existent `.getValue()`:
   - `topics/07-convex-problems-standard/widgets/js/reformulation-tool.js:263–269` — the `l1_norm` default
     and the change handler are silently discarded, so **selecting a problem does nothing**; the tool is
     permanently pinned to its initial ℓ₁ entry.
   - `topics/08-convex-problems-conic/widgets/js/solver-guide.js:96, 111` — `updateRecommendations()`
     throws, so the dropdown renders with **no output panel and no listener**.
   Both also pass `''` as the label, leaving the `<select>` with no accessible name. Any future caller of
   `createSelect` inherits the same trap — the contract belongs in the helper.
2. **`widgets/js/convergence-comparison.js:100`** (02) — `svg.selectAll("path").attr("d", null)` also clears
   axis and gridline paths: the axes vanish on the first Run and stay gone.
3. **`widgets/js/sdp-visualizer.js:114`** (08) — `isPSD = det >= 0` is only equivalent to PSD because the
   sliders clamp `x,y ∈ [0,4]`; the panel prints "Positive Semidefinite" without the precondition.
4. **`widgets/js/sdp-visualizer.js:129–133` with `static/js/widget-a11y.js:64`** (08) — under
   `prefers-reduced-motion`, `scheduleFrame` returns `null`, so exactly one frame renders and slider moves
   rotate a **frozen canvas**.
5. **`widgets/la_batch2.html`** (00 and 01, byte-identical) — "Pause" does not pause power iteration
   (`playing` gates only `phase`, not `powerAccum += dt`).
6. **`widgets/js/la_batch1.html` / `la_batch2.html`** (00) — `Pause`/mode controls are `<div class="btn" onclick>`;
   slider `<label>`s have no `for=`, so every range input is unnamed; `#readout` has no live region.
   `la_batch2.html:65,119,120` print literal `\(A\)` — the iframe loads no KaTeX, so raw TeX reaches the user.
7. **`topics/07` widget** — tabs are plain buttons with no `role="tab"`/`aria-selected`/arrow keys
   (`modern-components.js:41–77`); `**bold**` markdown is injected as raw HTML, so literal asterisks render.
8. **`topics/03:269–273`** — an empty "Interactive Tool: Convex Set Checker" box with no mount node and no
   loader; an HTML comment 600 lines later says it was merged into the lab.

## 3. Accessibility — the mechanism exists and is barely applied

`static/js/widget-a11y.js` supplies `installWidgetAccessibility`, which synthesises `aria-live="polite"` +
`role="status"` on `.widget-output`/`[id$='-display']`/`[id$='-result']`/`[id$='-status']`, fills missing
control labels, and installs keyboard pointer support. Measured on this tree:

- **3 of 33** widget files in lectures 00–09 call it (`convergence-comparison`, `polyhedron-visualizer`,
  `separating-hyperplane`). 17 of 33 import the module, 16 do not.
- **Zero** `aria-live` / `role="status"` / `role="alert"` anywhere in lectures 00–09 widgets as authored.
- **Lecture 09: 0 of 9** widgets reference `widget-a11y.js` — and it is the lecture with 12 canvases.
- **Lecture 07**: its single 27 KB widget has no accessibility layer and no labels.
- **Zero** `prefers-reduced-motion` handling in any lecture 00–09 widget. What exists globally is one CSS
  rule (`convex-unified.css:1457`) that zeroes animation/transition durations — which covers CSS motion but
  not canvas/JS animation loops.
- **9 of 9 `<iframe>` widgets in lecture 09 and 3 in lecture 01 have no `title`** (WCAG 4.1.2).
- `topics/03/widgets/js/convex-geometry-lab.js` is pointer-only: polygon drawing and set selection are SVG
  `<g>` click handlers with no `tabindex`/`role`, rebuilt on every render.

## 4. Visual assets — the largest single gap

### 4.1 73 titled figures contain only 54 distinct drawings

Comparing geometry only (coordinate sequences of `points`/`d`/`cx`/`cy`/`rx`/`ry`, metadata stripped),
ten groups share one drawing while carrying different titles:

| files | shared drawing |
|---|---|
| `cone-zoo`, `dual-cone-geometry`, `dual-norm-cones`, `hyperbolic-cone`, `second-order-cone`, `self-dual-cones` | **one** cone caricature |
| `composition-maps`, `division-counterexample`, `image-vs-preimage-ball`, `warping-grid` | **one** square→quadrilateral |
| `convex-hull`, `gonzo-shape`, `polyhedron-construction`, `trig-poly-intersection` | **one** hexagon |
| `least-squares-orthogonal-projection`, `orthonormal-coordinates`, `projection-onto-affine-set` | **one** projection sketch |
| `conditioning-geometry`, `zig-zag-ill-conditioning` | **one** axis-ratio sketch |
| `convex-composition-case1`, `convex-composition-case2` | **one** upward bowl |
| `determinant-area-orientation`, `determinant-volume-scaling` | **one** parallelogram |
| `diagonalization-eigenbasis`, `operator-norm-geometry` | **one** ellipse-frame |
| `duality-gap`, `vector-parallelogram` | **one** two-line diagram |
| `perspective-domain`, `pinhole-camera` | **one** rail drawing |

`DESIGN.md` §5 rejects exactly this ("a generic polygon or cone is not an acceptable substitute for a
spectrahedron, PSD slice, four-subspace decomposition, eigenframe, or epigraph"). Concretely: the figure
titled "Visualizing the intersection of infinite halfspaces" is drawn as a hexagon with no halfspaces; the
"polyhedron formed by intersecting halfspaces" has no halfspaces; "tangent hyperplanes" has no hyperplanes;
the two composition cases are the *same* upward bowl, so case 2's caption ("the concave inner function
curves down") contradicts its own drawing; `zig-zag-ill-conditioning` promises a gradient trajectory that
does not exist; `projection-onto-affine-set`/`orthonormal-coordinates` show a sketch whose caption labels
(q₁, q₂, coefficients) are not in the file.

Root cause: `tools/generate_figures.py` -- and its `data/generated-figures.json` input -- emits shared
placeholder bodies per scene family. The fix belongs in the generator, not in the HTML pages.
`tools/generate_figures.py --check` cannot catch it: it verifies determinism and count, not that the
geometry encodes the title.

### 4.2 Strong points worth keeping

All 73 carry `<title id>`, `<desc id>`, `role="img"` and `aria-labelledby="title desc"` — better than most
courses. Figure captions and provenance rows are complete. No duplicate media files.

### 4.3 Defects

- **28 of 73 `<desc>` values contain raw TeX** (`$\mathbf{p}=A\mathbf{x}^\star$`, `$\\|X\\|_{a,b}$`). KaTeX
  never runs inside an `<img>`-loaded SVG, so a screen reader reads dollars and backslashes.
- **44 of 73 `<desc>` begin with `Figure N:` boilerplate**, duplicating captions whose numbering then drifts
  from page numbering (a page's first figure is often "Figure 2"; `01` labels one asset "Figure 5b" while
  the asset's own desc says "Figure 7").
- **73 of 73 hardcode a dark panel** (`#0d1117`/`#151b23`), and **81 of 87 `<img>` embeds wrap them in
  `background: white`**. The stylesheet defines eight themes including `light` and `paper`, so in those
  themes every figure is a dark plate on a white card.
- **`shared/styles/widget-theme.css` is linked by no page**, so the whole `--color-*` token family it
  defines is dead: **206 `var(--color-*)` references with zero fallbacks**, five of them
  (`--color-accent-light`, `--color-danger`, `--color-primary-light`, `--color-success-light`,
  `--color-warning`) defined nowhere at all. Widget chrome and chart colours fall back to nothing.
- Several figures print marketing titles as two 18px bold lines inside the drawing (§5 forbids prose-as-figure-text).

### 4.4 Figure budget is inverted

Words per embedded figure: `03` 508, `04` 936, `00` 1049, `09` 1632, `01` 1568, `02` 3933, `05` **10 510**,
`07` **14 820**, `06` **15 393**, `08` **zero figures**. The lectures that are most geometric — convex
functions (epigraphs, sublevel sets), conjugates, polyhedra, cones and spectrahedra — are the ones with
almost no visual support, while the algebraic prerequisites get 22–28.

## 5. Pedagogy

1. **Hints fail the contract at scale.** The gate reports "104 exercise hints satisfy the non-answer
   first-move contract"; it checks that hints exist and are collapsed, not that they help. Measured reuse:
   `03` 19 hints / **1 distinct text**, `05` 9 / **1**, `04` 13 / 2, `06` 22 / 3, `09` 14 / 3, `08` 12 / 3,
   `02` 8 / 3, `07` 7 / 2 — a 62–95% boilerplate rate, with the two templates being
   "Write the definition or optimality condition the prompt asks you to establish…" and
   "Name the decision variables and any epigraph, slack, or lifted variables…". **Lectures 00 and 01 have
   zero hints for 33 exercises**, while their handoff text tells the learner to "keep hints closed on the
   first attempt".
2. **Solutions are not independently revealable in 01 and 06** — plain `div.solution-box`, open by default,
   only a global `body.hide-solutions` toggle. `DESIGN.md` §4 requires per-exercise independent reveal.
   00, 01, 02, 05, 06, 08 also leave exercises unhinted entirely (P5.11, P5.12, P7.7–P7.12 partial,
   P8.13–P8.20, P9.9/P9.12/P9.16, P4.12–P4.16, P3.19/P3.21).
3. **Exercise difficulty is concentrated in proofs.** Of 220 indexed exercises, 152 are "proof/derivation",
   28 "formulation", 20 "mixed", 12 "computation", 8 "conceptual" — in a course whose stated point is
   *modelling*. Distribution is also badly skewed: `06` 32, `00` 21, `03` 21, `08` 20 vs `02` 8 and
   `10`–`12`, `14`–`15` at 5 each.
4. **`07` has zero worked numeric examples and zero tables** across diet, transportation, Chebyshev,
   portfolio, LASSO, SVM and GP — every instance stops at "this is an LP/QP". No reader can check an answer.
   `08` likewise never computes a number.
5. **Mechanisms are named, not taught.** `02:1469–1509` presents the "model → canonicalize → solve"
   pipeline as five bullets with no worked instance, no definition of canonicalize, no verification metric —
   yet a learning objective claims the reader can do it.
6. **Unstated prerequisites.** `ri(·)` is used in `06` at four places and defined via `03` only; `06` uses
   "proper" without definition; `04` §3.2 relies on relative interiors it never defines; `09` has no
   prerequisites statement at all and inverts the chain by deriving LP duality in *lecture 02* §6.6.
7. **Proof boxes that contain no proof.** `05` has 8 (`:181–185, 197–200, 211–214, 1180–1188, 1230–1233,
   1661–1664, 1733–1736, 1773–1776`), `09` has 2 (`:449–452, 484–487`). Since `.proof-box` is
   default-collapsed with a "Proof" label, the reader expands a proof and finds a pointer.
8. **Quiz answers reachable near exercises.** `09:965–987` ("Gap Certificate Cookbook") sits inside §10 and
   contains the answers to P9.9 before the learner attempts it.

## 6. Structure and editorial

1. **Duplicate section numbers, invisible to the gates:** `03` has two `2.4` (`:453`, `:476`), `06` two `4.4`
   (`:612`, `:678`), `08` two `2.2` (`:304`, `:374`), `13` two `7.2`. Since `toc.js` indexes `h2`/`h3`, each
   pair appears twice in the sidebar.
2. **Duplicate figure embeds:** `03` embeds `affine-subspace.svg` and `norm-balls.svg` twice each;
   `00` embeds the same asset twice at `:190`/`:194`, `:1727`/`:1732`, `:1553`/`:1557`; `01` uses
   `diagonalization-eigenbasis.svg` in two slots with two different captions; `09` uses
   `supporting-hyperplanes-l1-linf-three-panels.svg` twice with two different claims.
3. **Cross-module duplication the module split hides:**
   - `04:453` Supporting Hyperplane Theorem and `04:299` Normal Cone are reproduced at `09:119` and `09:102`;
     `04:464` "Internalize: Optimality = Existence of a hyperplane…" appears verbatim at `09:130`.
   - `02:221` Optimal Value Definition, plus the infeasibility/unboundedness bullets, are reproduced at
     `09:88`.
   - `04` restates its own §3 theorem in Appendix A.6 (`:1013`).
   - LP dual derived four times in `09` (`:380`, `:571`, `:682`, `:1086`); LSE conjugate three times in `06`;
     Huber, Chebyshev center, LASSO and soft-margin SVM each appear in 2–4 lectures.
   - `00` §3/§7 and `01` §1/§2.4/§2.5 teach determinant, trace, eigenvalues, the spectral theorem and the
     Rayleigh quotient at the same depth; `01` P1.10 ≡ `00` P0.14.
   - Every lecture's learning handoff shares one identical sentence ("This is the point to stop rereading
     and retrieve the argument from memory.") — a template artefact, low severity but visible.
4. **Box inflation against the design contract.** `DESIGN.md` §3: "A box must change how the learner uses the
   content… Ordinary exposition should remain ordinary prose." Measured: `05` **158 boxes** in 2 666 lines
   (one per ~17 lines), `00` 122, `01` 40+, `03` 19 theorem-boxes + 17 proof-boxes + 21 solution-boxes +
   80 proof-steps, `06` 136 + 107 proof-steps, `07` 143, `09` 69. `insight` is the main offender — `00` uses
   it 18× for ordinary exposition, `05` 21×, `09` 14×.
5. **Heading depth decoupled from conceptual depth** (§4). `00`: 16 `h2` / 93 `h3` / **149 `h4`**; `05`:
   15 / 64 / 170; `06`: 12 / 69 / 123; `07`: 14 / 57 / 118. `h4` is being used as a box label, so headings
   no longer mark structure and `toc.js` (which reads only `h2`/`h3`) lists widget and exercise headings as
   peers of concept sections.
6. **Terminal layout is inconsistent.** The `<footer>` is emitted *before* the learning handoff in
   `00, 02, 03, 06, 07` (and outside `<article>` in `06`), while `10` has the correct order. `04` puts
   handoff → Appendix → Readings; `03` puts §8 → Readings → footer → handoff. The contract is not defined
   anywhere, and `tools/add_learning_handoffs.py` is the place to fix it once.
7. **AI-slop and register.** Recurring: stage-managed metaphor suites ("The Universal Translator", "The
   Compiler Logic", "The Language of Curvature", "The Gravity Table", "Pringles chip", "taco or half-pipe",
   "Rosetta Stone", "Swiss Army Knife"); "✓ You understand…" bullet spam; "That's the power of convex
   optimization!"; forced triads; bold-label soup ("The Arc: / The Bridge: / The Payoff:"); one-line
   closers (`03:1088` "The Convexity Trifecta"); "delving deep", "surprisingly transformed", "beautiful
   connection to entropy maximization", "Wait, why is this valid?" inside a proof step; em-dash density
   15–36 per lecture. `05:51–105` ("The Completion of the Trifecta") front-loads a retrospective table
   before any mathematics.
8. **Dead affordances.** `javascript:void(0)` "definition" links with no glossary target: `02:261,483,495,
   535,582,619`; `09:282,405` (`Lagrange dual function` / `problem` are absent from `data/glossary.json`, so
   `glossary-loader.js` leaves them inert); `07:61,78,95,384`.
9. **Unsupported metadata.** Every one of the ten lectures claims `Duration: 90 min`, from a 7 841-word page
   to a 23 084-word one with 4 widgets and 21 multi-part exercises. `DESIGN.md` §10 forbids asserting
   unmeasured properties; either label it "lecture slot" or derive it.
10. **Unstyled classes.** `.interpretation-box`, `.proof-step`, `.widget-output`, `.widget-note`,
    `.widget-btn`, `.subsection`, `.definition-link`, `.animation-figure`, `.animation-container` appear in
    HTML with no rule in any linked stylesheet, so several callouts and every figure wrapper render as bare
    divs.

## 7. Claims the documentation makes that the source does not support

- `docs/README.md` describes `tools/verify_academic_contracts.py` as checking "widget lifecycle/accessibility
  contracts". It checks unseeded `Math.random`, `new ResizeObserver`, raw `requestAnimationFrame`, and two
  hardcoded exact-input signatures — and it globs `topics/**/*.js` only. It contains **no `aria-live`,
  no `widget-a11y`, no label-binding, and no `.html` widget assertion.**
- Because of that glob, four standalone `.html` widget labs escape every widget check while containing
  exactly what the gate forbids for `.js`: `la_batch1.html` and `la_batch3.html` (2 raw
  `requestAnimationFrame` each, no `cancelAnimationFrame`), and `la_batch2.html` (**4 unseeded
  `Math.random()`** + 2 raw rAF). `la_batch2.html` is byte-identical in lectures 00 and 01, so the same
  defect ships twice.
- `toc.js:17` assigns `heading.id = parentSection.id` when an `h2` has no id, so at runtime every
  `.section-card` and its heading share an id. `verify_site.py`'s duplicate-id rule reads source only and
  reports green; the anchor resolution is the browser's first match.
- `README.md` calls `docs/AUDIT_REPORT.md` "audit findings, repairs, and verification boundary" — accurate —
  but the tree still contains the defects that report calls repaired-adjacent (see §1). Any repo-wide gate
  is checking presence, not agreement: lecture 09's Appendix A.1 restates a Slater proof *worse* than
  `proofs.html#proof-16`, and both files are in the tree.

## 8. What to do, in order

**Tier 1 — correctness (teaches wrong mathematics today).** §1 items 1–51 — 51 verified blockers, roughly 70
single-line edits. The nine worst: `05:1406`, `00:1831`, the four `Aλ` sites in `07`, the two incorrect or
unbounded exponential-cone programs in `08`, and lecture 09's four broken steps (`:1758`, `:1760`, `:1764`,
`:1341–1349`) — all of which `proofs.html#proof-16`/`#proof-17` state correctly already.

**Tier 2 — broken controls.** §2 items 1–8, starting with the `createSelect` contract, which breaks the
headline widget of both `07` and `08`.

**Tier 3 — figures.** Regenerate in `tools/generate_figures.py`: one drawing per claim (the ten shared groups
in §4.1), `t`-labelled cone, halfspaces drawn for polyhedra, a genuine conjugate figure with gap and
tangent, a gradient zig-zag, light/dark-neutral palettes or per-theme variants. Strip raw TeX from `<desc>`,
drop the `Figure N:` prefixes, and link `widget-theme.css` or inline the tokens.

**Tier 4 — hint bank.** Replace the two boilerplate templates with one first move per exercise, and write
33 hints for `00`/`01`. The gate cannot tell the difference; this is the single highest-value pedagogy fix.

**Tier 5 — consolidation.** Make one lecture own each duplicated object: `04` or `09` (separation/normal
cone, not both), `06` or `09` (conjugacy), `05`/`06` (the three shared widgets: currently two divergent forks
plus one byte-identical copy), `00`/`01`/`10` (least squares), `12`/`07`/`proofs.html#proof-23` (Chebyshev
center, quadruple-covered).

**Tier 6 — structure and editing.** Renumber duplicate sections, fix footers before handoffs once in the
generator, de-box `insight`, demote `h4` labels to bold lead-ins, cut the metaphor suites, and rewrite
`docs/README.md`'s description of `verify_academic_contracts.py` (or extend the checker to match it).

## 9. Verification boundary

- **Verified here:** all 13 project gates (green); every BLOCKER line number re-read in source; the `05:1406`
  inequality recomputed; the composition figure geometry compared; `--color-*` token resolution traced
  through linked stylesheets; `createSelect` signature vs both call sites; `Aλ` occurrences counted (4) vs
  `Aᵀλ` (0); the log-sum-exp program's variable occurrences read; duplicate section numbers and hint-reuse
  ratios computed for all 17 lectures; figure geometry clustered across all 73 assets (73 titles → 54
  drawings).
- **Not verified — reported, not asserted:** anything requiring a browser (rendered layout, actual
  `prefers-reduced-motion` behaviour, WebGL, screen-reader output, contrast) and anything requiring an
  external source. **This host has no network access**, so no claim was checked against Boyd–Vandenberghe,
  Rockafellar or Wikipedia. Items flagged `NEEDS-AUTHORITATIVE-CHECK` in the reviewer reports — solver
  complexity claims, the Goemans–Williamson constant, ECOS/MOSEK/SCS capability matrices, Karmarkar/Nesterov
  attributions, `(3.47)`-style bare exercise numbers, and the `references.html` chapter/part pairings — remain
  unconfirmed and should be checked against `references.html` and the books.
- Two reviewer claims were checked and **not** adopted: that SVG `<title>`/`<desc>` are missing (they are
  present on all 73 — a regex artefact), and that some figures are byte-identical (they are not; the shared
  *geometry* claim in §4.1 is the correct one). The `widget-a11y` "loaded by 0/13 widgets" figure was also
  corrected: 17 of 33 import it, 3 of 33 call it.
