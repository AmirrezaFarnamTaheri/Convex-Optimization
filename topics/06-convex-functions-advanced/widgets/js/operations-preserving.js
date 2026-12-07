/**
 * Lecture 06 loader for a shared widget.
 *
 * The operations-preserving widget has a single canonical implementation in
 * `topics/05-convex-functions-basics/widgets/js/operations-preserving.js`
 * (lecture 05 owns it). This module only re-exports it so the two lectures
 * cannot drift; make widget changes in the canonical file. The composition
 * case warns whenever the outer function is not monotone on the range of the
 * inner one, so the panel never claims a preservation the rule does not give.
 */
export { initOperationsPreserving } from "../../../05-convex-functions-basics/widgets/js/operations-preserving.js";
