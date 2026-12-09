# Pull request review and integration record

Repository: [AmirrezaFarnamTaheri/Convex-Optimization](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization)

This record tracks the PR set reviewed against the `main` state after the curriculum audit integration. A PR is marked merged only after GitHub confirms it. Old branches are treated as source material when their diffs would restore pre-audit content.

## Merged

| PR | Result |
|---|---|
| [#116](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/116) | Main curriculum audit. Merged into `main`. |
| [#70](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/70) | Its useful duality changes were carried to `main` through #117. |
| [#117](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/117) | Follow-up that integrates the #70 corrections on top of #116. Merged into `main`. |

## Reviewed; selective port or closure required

| PR | Review finding | Disposition |
|---|---|---|
| [#115](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/115) | Useful curriculum, notation, pedagogy, assessment, widget, and glossary material. Its 211-entry schema-v2 index and 16-lecture inventory are stale against the current 220-entry schema-v4 index and 17-lecture tree. Its widget-loader description also does not match the current `main`. | Port updated documentation and validated glossary terms; do not merge the branch wholesale. |
| [#112](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/112) | Large prose conversion removes substantial structured content and is based on pre-audit lecture files. The Charnes-Cooper positivity condition is already explicit in current L02; the general LMI form is taught in L08. | Do not merge. Port only a verified mathematical correction if a current gap remains. |
| [#113](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/113) | Overlaps #112 and converts definitions and proof structures into prose. Its base predates #116. | Do not merge. |
| [#109](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/109) | Figure renumbering and CSS cleanup are attached to older lecture pages. The branch removes current rigor supplements and extensions from L10–L15. | Do not merge wholesale; retain current main content. |
| [#108](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/108) | Raises body line-height to 1.7, doubles borders, and changes shadows/padding without current browser evidence. | Do not merge without rendered comparison. |
| [#98](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/98) | Geometry refactor removes proof and explanatory material present in current audited lectures. | Do not merge. |
| [#94](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/94) | Contains useful stepwise Cauchy-Schwarz and QR proof presentation, but its Cauchy-Schwarz equality argument needs the zero-vector case. | Port corrected proof improvements; do not merge old branch. |
| [#93](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/93) | Overlaps #94 and repeats the incomplete Cauchy-Schwarz equality argument. | Do not merge. |
| [#90](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/90) | Older UI/content patch also removes a collection of verification scripts and screenshots. | Do not merge. |
| [#88](https://github.com/AmirrezaFarnamTaheri/Convex-Optimization/pull/88) | Reports an empty diff against the reviewed base. | Close as empty if the current GitHub diff remains empty. |

## Verification boundary

The GitHub connector can inspect and update repository content, but this pass did not have a local checkout or a working browser test environment. No GitHub Actions workflow files were present in the inspected repository tree. Therefore this record does not claim that the local release suite or rendered browser checks were run. Use `docs/SETUP.md` before merging code or content changes that require those checks.
