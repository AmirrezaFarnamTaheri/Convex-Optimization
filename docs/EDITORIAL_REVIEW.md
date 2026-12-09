# Editorial and design review record

Reviewed against `main` after #116 and #117 were merged.

## Scope

The review covered all 17 lecture pages, the homepage, README, design contract, audit report, setup instructions, problem index, glossary, and the remaining open PR diffs.

## Findings

- The first-pass pattern scan found no occurrences of common throat-clearing, faux-insight, significance-inflation, or templated-conclusion phrases in the lecture text. The scan is a locator, not a writing score or an authorship detector.
- Some flagged vocabulary is legitimate technical language. “Robust” appears in robust optimization and robust regression; “key” appears in headings and mathematical explanations; “rather than” and related contrasts often distinguish actual mathematical cases. These were not globally replaced.
- The lecture pages use structured lists for axioms, cases, assumptions, algorithms, and problem families. Those structures are useful for technical reading and should not be converted wholesale into prose.
- L10–L15 contain current rigor supplements, extensions, and verification checklists absent from the older #109 versions. The older pages must not replace the audited material.
- The #115 documentation suite predates the current 17-lecture tree and uses a schema-v2 problem index with 211 entries. The current source uses schema v4 with 220 entries and different anchor fields. The old generated index must not be copied.
- Current L02 already states the strict-positive denominator condition for its Charnes-Cooper example. L08 already gives the general affine LMI form. Those review suggestions do not require duplicating the material in L02.
- The Cauchy-Schwarz proof in current L00 states the equality case without proving it and does not isolate the zero-vector case. This pass adds the missing reasoning.
- The syllabus repeated the same widget and diagram counts across lectures, although the repository inventory varies by lecture. Those columns were removed instead of preserving unsupported counts.
- The QR section in L01 gives the Gram-Schmidt construction briefly. This pass expands the construction into a proof that makes orthogonality and triangular structure explicit.

## Design boundary

The existing visual contract in `DESIGN.md` is retained. The PR #108 CSS changes were not accepted because their increased line height and heavier borders were not compared in a live browser. No claim is made that the current pages have passed a new desktop/mobile visual regression run.

## Tool and evidence limits

The Zero Slop and human-prose rules were applied as editorial guidance and source-to-edit checks. No hosted prose-editing service was used for repository text. No numeric writing score is claimed. A local checkout and browser were unavailable in this pass, so the repository release commands and rendered visual checks remain unverified.
