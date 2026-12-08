/**
 * Lecture 06 loader for a shared widget.
 *
 * The Hessian eigenvalue heatmap has a single canonical implementation in
 * `topics/05-convex-functions-basics/widgets/js/hessian-heatmap.js` (lecture 05
 * owns it). This module only re-exports it so the two lectures cannot drift;
 * make widget changes in the canonical file.
 */
export { initHessianHeatmap } from "../../../05-convex-functions-basics/widgets/js/hessian-heatmap.js";
