/**
 * Widget: Robust Geometry Optimizer
 *
 * Compares the smallest enclosing circle of nominal points with the exact
 * robust counterpart for equal-radius Euclidean uncertainty balls. If every
 * point may move by at most delta, the optimal center is unchanged and the
 * worst-case radius is r_nominal + delta.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

const EPS = 1e-9;

function circleFromPair(a, b) {
  const c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  return { c, r: Math.hypot(a[0] - c[0], a[1] - c[1]) };
}

function circleFromTriple(a, b, c) {
  const d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]));
  if (Math.abs(d) < EPS) return null;
  const aa = a[0] ** 2 + a[1] ** 2;
  const bb = b[0] ** 2 + b[1] ** 2;
  const cc = c[0] ** 2 + c[1] ** 2;
  const ux = (aa * (b[1] - c[1]) + bb * (c[1] - a[1]) + cc * (a[1] - b[1])) / d;
  const uy = (aa * (c[0] - b[0]) + bb * (a[0] - c[0]) + cc * (b[0] - a[0])) / d;
  return { c: [ux, uy], r: Math.hypot(a[0] - ux, a[1] - uy) };
}

function encloses(circle, points) {
  return points.every((p) => Math.hypot(p[0] - circle.c[0], p[1] - circle.c[1]) <= circle.r + 1e-7);
}

function smallestEnclosingCircle(points) {
  if (points.length === 0) return null;
  let best = { c: [...points[0]], r: 0 };
  if (encloses(best, points)) return best;
  best = null;

  for (let i = 0; i < points.length; i += 1) {
    for (let j = i + 1; j < points.length; j += 1) {
      const candidate = circleFromPair(points[i], points[j]);
      if (encloses(candidate, points) && (!best || candidate.r < best.r)) best = candidate;
    }
  }
  for (let i = 0; i < points.length; i += 1) {
    for (let j = i + 1; j < points.length; j += 1) {
      for (let k = j + 1; k < points.length; k += 1) {
        const candidate = circleFromTriple(points[i], points[j], points[k]);
        if (candidate && encloses(candidate, points) && (!best || candidate.r < best.r)) best = candidate;
      }
    }
  }
  return best;
}

export async function initRobustGeometryOptimizer(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  container.innerHTML = `
    <div class="robust-geo-widget">
      <div class="widget-controls" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.75rem">
        <div class="control-group">
          <label for="uncertainty-slider">Uncertainty radius (δ):</label>
          <input type="range" id="uncertainty-slider" min="0" max="1" step="0.05" value="0.5">
          <span id="uncertainty-val">0.50</span>
        </div>
        <div class="control-group">
          <input type="checkbox" id="show-nominal-cb" checked>
          <label for="show-nominal-cb">Show nominal solution</label>
        </div>
        <button id="rg-reset-btn">Reset points</button>
      </div>
      <div class="widget-canvas-container"></div>
      <p class="widget-instructions">Drag a point. The robust circle covers every δ-ball around the nominal samples.</p>
      <div id="rg-output" class="widget-output" aria-live="polite"></div>
    </div>`;

  const uncertaintySlider = container.querySelector("#uncertainty-slider");
  const uncertaintyVal = container.querySelector("#uncertainty-val");
  const showNominalCb = container.querySelector("#show-nominal-cb");
  const resetBtn = container.querySelector("#rg-reset-btn");
  const plotContainer = container.querySelector(".widget-canvas-container");
  const outputDiv = container.querySelector("#rg-output");

  const defaultPoints = [[-2, -1], [1, -2], [0, 2]];
  let points = structuredClone(defaultPoints);
  const margin = { top: 20, right: 20, bottom: 40, left: 40 };
  const width = Math.max(320, (plotContainer.clientWidth || 540) - margin.left - margin.right);
  const height = 340;

  const svg = d3.select(plotContainer).append("svg")
    .attr("width", "100%").attr("height", height + margin.top + margin.bottom)
    .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
    .append("g").attr("transform", `translate(${margin.left},${margin.top})`);
  const x = d3.scaleLinear().domain([-5, 5]).range([0, width]);
  const y = d3.scaleLinear().domain([-5, 5]).range([height, 0]);
  svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
  svg.append("g").call(d3.axisLeft(y));

  const nominalCircle = svg.append("circle").attr("stroke", "var(--color-primary)").attr("fill", "none").attr("stroke-width", 1.5).attr("stroke-dasharray", "4 2");
  const robustCircle = svg.append("circle").attr("stroke", "var(--color-danger)").attr("stroke-width", 2).attr("fill", "none");
  const pointsGroup = svg.append("g");
  const unitsToPixels = width / 10;

  const pointDrag = d3.drag().on("drag", function onDrag(event, point) {
    point[0] = x.invert(event.x);
    point[1] = y.invert(event.y);
    update();
  });

  function update() {
    const delta = Number(uncertaintySlider.value);
    uncertaintyVal.textContent = delta.toFixed(2);

    pointsGroup.selectAll("g.point-group").data(points).join((enter) => {
      const group = enter.append("g").attr("class", "point-group").style("cursor", "move");
      group.append("circle").attr("class", "uncertainty-disk").attr("fill", "var(--color-primary-light)").attr("opacity", 0.5);
      group.append("circle").attr("class", "center-point").attr("r", 4).attr("fill", "var(--color-primary)");
      return group;
    }).call(pointDrag)
      .call(keyboardNudge("Uncertain sample point", (dx, dy, point) => { point[0] += dx; point[1] += dy; update(); }, { step: 0.1 }))
      .attr("transform", (d) => `translate(${x(d[0])},${y(d[1])})`)
      .select(".uncertainty-disk").attr("r", delta * unitsToPixels);

    const nominal = smallestEnclosingCircle(points);
    if (!nominal) return;
    const robust = { c: nominal.c, r: nominal.r + delta };

    nominalCircle
      .attr("cx", x(nominal.c[0])).attr("cy", y(nominal.c[1]))
      .attr("r", nominal.r * unitsToPixels)
      .style("display", showNominalCb.checked ? "block" : "none");
    robustCircle
      .attr("cx", x(robust.c[0])).attr("cy", y(robust.c[1]))
      .attr("r", robust.r * unitsToPixels);

    outputDiv.innerHTML = `${showNominalCb.checked ? `<b>Nominal:</b> center (${nominal.c[0].toFixed(2)}, ${nominal.c[1].toFixed(2)}), radius ${nominal.r.toFixed(2)}<br>` : ""}<b>Robust:</b> same center, radius ${robust.r.toFixed(2)} = ${nominal.r.toFixed(2)} + ${delta.toFixed(2)}.`;
  }

  [uncertaintySlider, showNominalCb].forEach((el) => el.addEventListener("input", update));
  resetBtn.addEventListener("click", () => { points = structuredClone(defaultPoints); update(); });
  installWidgetAccessibility(container);
  update();
}
