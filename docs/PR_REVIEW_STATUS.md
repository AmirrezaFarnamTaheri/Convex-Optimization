# Pull request review and integration record

Repository: [AmirrezaFarnamTaheri/Convex-Optimization](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization)

This record tracks the PR set reviewed against the `main` state after the curriculum audit integration. A PR is marked merged only after GitHub confirms it. Old branches are treated as source material when their diffs would restore pre-audit content.

## Merged

| PR | Result |
|---|---|
| [#116](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/116) | Main curriculum audit. Merged into `main`. |
| [#70](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/70) | Its useful duality changes were carried to `main` through #117. The original PR merged into the audit branch. |
| [#117](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/117) | Follow-up that integrates the #70 corrections on top of #116. Merged into `main`. |
| [#118](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/118) | Repository-wide editorial/design contracts, current curriculum documentation, glossary anchors, and proof clarifications. Merged into `main`. |

## Closed as superseded or empty

| PR | Review finding | Disposition |
|---|---|---|
| [#115](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/115) | Useful documentation and glossary ideas. Its 211-entry schema-v2 index, 16-lecture inventory, and widget-loader description are stale. | Closed. Updated documentation, glossary terms, and anchors were ported in #118; stale generated data and old lecture edits were omitted. |
| [#112](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/112) | Large prose conversion removes useful structured content and is based on pre-audit lecture files. The denominator condition is already explicit in L02; the general LMI form is taught in L08. | Closed. The SVD orthonormality argument and LMI cross-reference were addressed in #118; the broad prose rewrite was rejected. |
| [#113](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/113) | Overlaps #112 and rewrites pre-audit L00/L02 content. | Closed as superseded by #116 and #118. |
| [#109](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/109) | Figure renumbering and CSS cleanup are attached to older pages; its L13–L15 versions omit current rigor supplements and verification checklists. | Closed. Current audited lecture content retained; visual changes require a fresh browser review. |
| [#108](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/108) | Changes line-height, borders, shadows, and padding without current browser evidence. | Closed. No CSS change was adopted without rendered comparison. |
| [#98](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/98) | Geometry refactor removes proof and explanatory material present in current audited lectures. | Closed as superseded by #116. |
| [#94](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/94) | Contains useful stepwise Cauchy-Schwarz and QR proof presentation, but its equality argument needs the zero-vector case. | Closed. Corrected Cauchy-Schwarz and QR proofs were ported in #118. |
| [#93](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/93) | Overlaps #94 and repeats the incomplete Cauchy-Schwarz equality argument. | Closed as superseded by #118. |
| [#90](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/90) | Older UI/content patch also removes a collection of verification scripts and screenshots. | Do not merge. |
| [#88](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/88) | Empty diff against the reviewed base. | Closed as empty. |

## Verification boundary

The GitHub connector was used to inspect and update repository content. This pass did not have a local checkout or a working browser test environment, and no GitHub Actions workflow files were present in the inspected tree. The local release suite and rendered browser checks therefore remain unverified. Run the commands in `docs/SETUP.md` before the next release that includes code or content changes requiring those checks.
