/**
 * Lecture 06 loader for a shared widget.
 *
 * The convex-function inspector has a single canonical implementation in
 * `topics/05-convex-functions-basics/widgets/js/convex-function-inspector.js`
 * (lecture 05 owns it). This module only re-exports it so the two lectures can
 * never drift apart again; make widget changes in the canonical file.
 */
export { initConvexFunctionInspector } from "../../../05-convex-functions-basics/widgets/js/convex-function-inspector.js";
