/** Widget: Chebyshev center of a convex polygon via a tiny active-set LP. */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";

const EPS = 1e-8;

function solve3x3(A, b) {
  const m = A.map((row, i) => [...row, b[i]]);
  for (let col = 0; col < 3; col += 1) {
    let pivot = col;
    for (let r = col + 1; r < 3; r += 1) if (Math.abs(m[r][col]) > Math.abs(m[pivot][col])) pivot = r;
    if (Math.abs(m[pivot][col]) < EPS) return null;
    [m[col], m[pivot]] = [m[pivot], m[col]];
    const scale = m[col][col];
    for (let j = col; j < 4; j += 1) m[col][j] /= scale;
    for (let r = 0; r < 3; r += 1) {
      if (r === col) continue;
      const factor = m[r][col];
      for (let j = col; j < 4; j += 1) m[r][j] -= factor * m[col][j];
    }
  }
  return m.map((row) => row[3]);
}

function polygonArea(poly) {
  let area = 0;
  for (let i = 0; i < poly.length; i += 1) {
    const a = poly[i]; const b = poly[(i + 1) % poly.length];
    area += a[0] * b[1] - b[0] * a[1];
  }
  return area / 2;
}

function chebyshevCenter(poly) {
  if (poly.length < 3) return null;
  const ccw = polygonArea(poly) > 0;
  const constraints = [];
  for (let i = 0; i < poly.length; i += 1) {
    const p = poly[i]; const q = poly[(i + 1) % poly.length];
    const dx = q[0] - p[0]; const dy = q[1] - p[1];
    const len = Math.hypot(dx, dy);
    if (len < EPS) continue;
    const nx = (ccw ? dy : -dy) / len;
    const ny = (ccw ? -dx : dx) / len;
    constraints.push({ a: [nx, ny, 1], b: nx * p[0] + ny * p[1] });
  }
  constraints.push({ a: [0, 0, -1], b: 0 });
  let best = null;
  for (let i = 0; i < constraints.length; i += 1) {
    for (let j = i + 1; j < constraints.length; j += 1) {
      for (let k = j + 1; k < constraints.length; k += 1) {
        const picked = [constraints[i], constraints[j], constraints[k]];
        const x = solve3x3(picked.map((c) => c.a), picked.map((c) => c.b));
        if (!x || x[2] < -EPS) continue;
        if (!constraints.every((c) => c.a[0] * x[0] + c.a[1] * x[1] + c.a[2] * x[2] <= c.b + 2e-7)) continue;
        if (!best || x[2] > best.r) best = { center: [x[0], x[1]], r: Math.max(0, x[2]) };
      }
    }
  }
  return best;
}

export async function initChebyshevCenter(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = `
    <div class="chebyshev-center-widget">
      <div class="widget-controls"><span>Presets:</span>
        <button class="preset-btn" data-shape="triangle">Triangle</button>
        <button class="preset-btn" data-shape="square">Square</button>
        <button class="preset-btn" data-shape="house">House</button>
        <button id="reset-cc-btn">Clear polygon</button>
      </div>
      <div class="widget-canvas-container"></div>
      <p class="widget-instructions">Click to add vertices. The largest inscribed Euclidean circle solves max r subject to aᵢᵀx + r ≤ bᵢ.</p>
      <div id="cc-output" class="widget-output" aria-live="polite"></div>
    </div>`;

  const plot = container.querySelector(".widget-canvas-container");
  const output = container.querySelector("#cc-output");
  const width = Math.max(320, (plot.clientWidth || 540) - 80); const height = 340;
  const svg = d3.select(plot).append("svg").attr("width", "100%").attr("height", 400).attr("viewBox", `0 0 ${width + 80} 400`).append("g").attr("transform", "translate(40,20)");
  const x = d3.scaleLinear().domain([-5, 5]).range([0, width]); const y = d3.scaleLinear().domain([-5, 5]).range([height, 0]);
  svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x)); svg.append("g").call(d3.axisLeft(y));
  const polyPath = svg.append("path").attr("fill", "var(--color-primary-light)").attr("stroke", "var(--color-primary)").attr("stroke-width", 2);
  const centerPoint = svg.append("circle").attr("fill", "var(--color-success)").attr("r", 5);
  const circle = svg.append("circle").attr("fill", "var(--color-success-light)").attr("stroke", "var(--color-success)").attr("opacity", .7);
  const pointsGroup = svg.append("g");
  let points = [];

  svg.append("rect").attr("width", width).attr("height", height).style("fill", "none").style("pointer-events", "all").on("click", (event) => {
    const [mx, my] = d3.pointer(event, svg.node()); points.push([x.invert(mx), y.invert(my)]); draw();
  });
  function draw() {
    pointsGroup.selectAll("circle").data(points).join("circle").attr("cx", (d) => x(d[0])).attr("cy", (d) => y(d[1])).attr("r", 4).attr("fill", "var(--color-primary)");
    const hull = points.length > 2 ? d3.polygonHull(points) : points;
    const path = hull.length ? d3.line().x((d) => x(d[0])).y((d) => y(d[1]))(hull) + (hull.length > 2 ? "Z" : "") : "";
    polyPath.attr("d", path);
    const result = chebyshevCenter(hull);
    if (!result) { centerPoint.style("display", "none"); circle.style("display", "none"); output.textContent = hull.length < 3 ? "Add at least three non-collinear points." : "The polygon is degenerate."; return; }
    centerPoint.attr("cx", x(result.center[0])).attr("cy", y(result.center[1])).style("display", "block");
    circle.attr("cx", x(result.center[0])).attr("cy", y(result.center[1])).attr("r", result.r * width / 10).style("display", "block");
    output.innerHTML = `Center: (${result.center[0].toFixed(3)}, ${result.center[1].toFixed(3)}), radius: <strong>${result.r.toFixed(3)}</strong>`;
  }
  const presets = { triangle: [[-4,-3],[4,-3],[0,4]], square: [[-3,-3],[3,-3],[3,3],[-3,3]], house: [[-3,-2],[3,-2],[3,2],[0,5],[-3,2]] };
  container.querySelectorAll(".preset-btn").forEach((button) => button.addEventListener("click", () => { points = structuredClone(presets[button.dataset.shape]); draw(); }));
  container.querySelector("#reset-cc-btn").addEventListener("click", () => { points = []; draw(); });
  points = structuredClone(presets.triangle); draw();
}
