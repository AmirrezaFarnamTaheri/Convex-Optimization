/** Widget: exact Euclidean distance between two convex polygons. */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

const EPS = 1e-9;
const dist2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2;

function closestPointOnSegment(p, a, b) {
  const vx = b[0] - a[0];
  const vy = b[1] - a[1];
  const denom = vx * vx + vy * vy;
  if (denom < EPS) return [...a];
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / denom));
  return [a[0] + t * vx, a[1] + t * vy];
}

function segmentIntersection(a, b, c, d) {
  const r = [b[0] - a[0], b[1] - a[1]];
  const s = [d[0] - c[0], d[1] - c[1]];
  const cross = (u, v) => u[0] * v[1] - u[1] * v[0];
  const den = cross(r, s);
  if (Math.abs(den) < EPS) return null;
  const ca = [c[0] - a[0], c[1] - a[1]];
  const t = cross(ca, s) / den;
  const u = cross(ca, r) / den;
  if (t < -EPS || t > 1 + EPS || u < -EPS || u > 1 + EPS) return null;
  return [a[0] + t * r[0], a[1] + t * r[1]];
}

function edges(poly) {
  if (poly.length <= 1) return [];
  if (poly.length === 2) return [[poly[0], poly[1]]];
  return poly.map((p, i) => [p, poly[(i + 1) % poly.length]]);
}

function pointInConvexSet(p, poly) {
  if (poly.length < 3) return false;
  return d3.polygonContains(poly, p);
}

function convexSetDistance(poly1, poly2) {
  if (!poly1.length || !poly2.length) return null;
  if (pointInConvexSet(poly1[0], poly2)) return { distance: 0, p1: poly1[0], p2: poly1[0] };
  if (pointInConvexSet(poly2[0], poly1)) return { distance: 0, p1: poly2[0], p2: poly2[0] };

  for (const [a, b] of edges(poly1)) {
    for (const [c, d] of edges(poly2)) {
      const hit = segmentIntersection(a, b, c, d);
      if (hit) return { distance: 0, p1: hit, p2: hit };
    }
  }

  let best = { d2: Infinity, p1: poly1[0], p2: poly2[0] };
  const consider = (p1, p2) => {
    const candidate = dist2(p1, p2);
    if (candidate < best.d2) best = { d2: candidate, p1: [...p1], p2: [...p2] };
  };

  if (poly2.length === 1) poly1.forEach((p) => consider(p, poly2[0]));
  else for (const p of poly1) for (const [a, b] of edges(poly2)) consider(p, closestPointOnSegment(p, a, b));
  if (poly1.length === 1) poly2.forEach((p) => consider(poly1[0], p));
  else for (const p of poly2) for (const [a, b] of edges(poly1)) consider(closestPointOnSegment(p, a, b), p);

  return { distance: Math.sqrt(best.d2), p1: best.p1, p2: best.p2 };
}

export async function initDistanceBetweenSets(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = `
    <div class="distance-sets-widget">
      <div class="widget-controls">
        <span>Editing:</span>
        <input type="radio" id="edit-set1" name="edit-set" value="set1" checked><label for="edit-set1">Set 1</label>
        <input type="radio" id="edit-set2" name="edit-set" value="set2"><label for="edit-set2">Set 2</label>
        <button id="reset-ds-btn">Reset</button><button id="clear-ds-btn">Clear all</button>
      </div>
      <div class="widget-canvas-container"></div>
      <p class="widget-instructions">Select a set, then click to add or drag vertices. The witness segment updates immediately.</p>
      <div class="widget-output" id="distance-output" aria-live="polite"></div>
    </div>`;

  const plotContainer = container.querySelector(".widget-canvas-container");
  const outputDiv = container.querySelector("#distance-output");
  const resetBtn = container.querySelector("#reset-ds-btn");
  const clearBtn = container.querySelector("#clear-ds-btn");
  const margin = { top: 20, right: 20, bottom: 40, left: 40 };
  const width = Math.max(320, (plotContainer.clientWidth || 540) - margin.left - margin.right);
  const height = 340;
  const svg = d3.select(plotContainer).append("svg").attr("width", "100%").attr("height", height + 60)
    .attr("viewBox", `0 0 ${width + 80} ${height + 60}`).append("g").attr("transform", "translate(40,20)");
  const x = d3.scaleLinear().domain([-5, 5]).range([0, width]);
  const y = d3.scaleLinear().domain([-5, 5]).range([height, 0]);
  svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
  svg.append("g").call(d3.axisLeft(y));

  const defaults = { set1: [[-3, -1], [-1, -2], [-2, -3]], set2: [[1, 1], [3, 2], [2, 3]] };
  let poly1 = structuredClone(defaults.set1);
  let poly2 = structuredClone(defaults.set2);
  let current = "set1";
  const path1 = svg.append("path").attr("fill", "var(--color-primary-light)").attr("stroke", "var(--color-primary)");
  const path2 = svg.append("path").attr("fill", "var(--color-accent-light)").attr("stroke", "var(--color-accent)");
  const witness = svg.append("line").attr("stroke", "var(--color-danger)").attr("stroke-width", 2.5).style("pointer-events", "none");
  const group1 = svg.append("g");
  const group2 = svg.append("g");
  const line = d3.line().x((d) => x(d[0])).y((d) => y(d[1]));

  container.querySelectorAll('input[name="edit-set"]').forEach((radio) => radio.addEventListener("change", (event) => { current = event.target.value; }));
  const drag = d3.drag().on("drag", (event, point) => { point[0] = x.invert(event.x); point[1] = y.invert(event.y); draw(); });
  svg.append("rect").attr("width", width).attr("height", height).style("fill", "none").style("pointer-events", "all")
    .on("click", (event) => {
      const [mx, my] = d3.pointer(event, svg.node());
      (current === "set1" ? poly1 : poly2).push([x.invert(mx), y.invert(my)]);
      draw();
    });

  function hull(points) { return points.length > 2 ? d3.polygonHull(points) : points; }
  function drawPath(path, points) {
    const h = hull(points);
    path.attr("d", h.length ? line(h) + (h.length > 2 ? "Z" : "") : "");
    return h;
  }
  function draw() {
    const h1 = drawPath(path1, poly1);
    const h2 = drawPath(path2, poly2);
    group1.selectAll("circle").data(poly1).join("circle").attr("cx", (d) => x(d[0])).attr("cy", (d) => y(d[1])).attr("r", 5).attr("fill", "var(--color-primary)").style("cursor", "move").call(drag)
      .call(keyboardNudge("Convex-set vertex", (dx, dy, point) => { point[0] += dx; point[1] += dy; draw(); }, { step: 0.1 }));
    group2.selectAll("circle").data(poly2).join("circle").attr("cx", (d) => x(d[0])).attr("cy", (d) => y(d[1])).attr("r", 5).attr("fill", "var(--color-accent)").style("cursor", "move").call(drag)
      .call(keyboardNudge("Convex-set vertex", (dx, dy, point) => { point[0] += dx; point[1] += dy; draw(); }, { step: 0.1 }));
    const result = convexSetDistance(h1, h2);
    if (!result) {
      witness.style("display", "none");
      outputDiv.textContent = "Define both sets to calculate a distance.";
      return;
    }
    witness.attr("x1", x(result.p1[0])).attr("y1", y(result.p1[1])).attr("x2", x(result.p2[0])).attr("y2", y(result.p2[1])).style("display", "block");
    outputDiv.innerHTML = `Shortest distance: <strong>${result.distance.toFixed(3)}</strong>`;
  }

  resetBtn.addEventListener("click", () => { poly1 = structuredClone(defaults.set1); poly2 = structuredClone(defaults.set2); draw(); });
  clearBtn.addEventListener("click", () => { poly1 = []; poly2 = []; draw(); });
  installWidgetAccessibility(container, { keyboardPointerTarget: svg.select("rect").node() });
  draw();
}
