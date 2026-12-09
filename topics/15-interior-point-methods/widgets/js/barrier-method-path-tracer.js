/**
 * Widget: Barrier Method Path Tracer
 *
 * Traces the minimizer of
 *     t c^T x - sum_i log(b_i - a_i^T x)
 * for two-dimensional polyhedra. The Newton system is solved directly in
 * JavaScript so the picture and the mathematics use the same implementation.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initBarrierPathTracer(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="barrier-tracer-widget">
            <div class="widget-controls">
                <div class="control-group">
                    <label for="bt-set-select">Feasible set</label>
                    <select id="bt-set-select">
                        <option value="box">Box</option>
                        <option value="polytope">Polytope</option>
                    </select>
                </div>
                <div class="control-group">
                    <label for="t-slider">Barrier parameter t: <span id="t-val-display">1.0</span></label>
                    <input type="range" id="t-slider" min="-1" max="3" step="0.1" value="0">
                </div>
            </div>
            <div class="widget-canvas-container"></div>
            <p id="bt-status" class="widget-status" aria-live="polite"></p>
            <p class="widget-instructions">Drag the red objective handle. Larger t gives the linear objective more weight, so the barrier minimizer approaches the constrained optimum.</p>
        </div>
    `;

    const tSlider = container.querySelector("#t-slider");
    const tValDisplay = container.querySelector("#t-val-display");
    const setSelect = container.querySelector("#bt-set-select");
    const plotContainer = container.querySelector(".widget-canvas-container");
    const status = container.querySelector("#bt-status");

    let c = [-1, -2];
    const sets = {
        box: {
            A: [[-1, 0], [0, -1], [1, 0], [0, 1]],
            b: [0, 0, 1, 1],
            interior: [0.5, 0.5],
            domain: [-0.1, 1.1],
        },
        polytope: {
            A: [[-1, 0], [0, -1], [1, 1], [0.2, 1]],
            b: [0, 0, 1.5, 1.2],
            interior: [0.35, 0.35],
            domain: [-0.1, 1.6],
        },
    };

    const margin = { top: 20, right: 20, bottom: 40, left: 45 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 400 - margin.top - margin.bottom;

    const rootSvg = d3.select(plotContainer).append("svg")
        .attr("width", "100%")
        .attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`);

    const svg = rootSvg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
    const x = d3.scaleLinear().range([0, width]);
    const y = d3.scaleLinear().range([height, 0]);
    const xAxis = svg.append("g").attr("transform", `translate(0,${height})`);
    const yAxis = svg.append("g");
    const visGroup = svg.append("g");

    const defs = rootSvg.append("defs");
    defs.append("marker")
        .attr("id", `arrow-c-${containerId}`)
        .attr("viewBox", "0 -5 10 10")
        .attr("refX", 10)
        .attr("refY", 0)
        .attr("markerWidth", 6)
        .attr("markerHeight", 6)
        .attr("orient", "auto")
        .append("path")
        .attr("d", "M0,-5L10,0L0,5")
        .attr("fill", "var(--color-danger)");

    function slacks(A, b, point) {
        return b.map((bi, i) => bi - A[i][0] * point[0] - A[i][1] * point[1]);
    }

    function objective(A, b, point, t) {
        const s = slacks(A, b, point);
        if (s.some(value => value <= 0)) return Number.NaN;
        return t * (c[0] * point[0] + c[1] * point[1]) - s.reduce((sum, value) => sum + Math.log(value), 0);
    }

    function newtonMinimize(spec, t) {
        const { A, b } = spec;
        let point = [...spec.interior];
        let iterations = 0;

        for (; iterations < 60; iterations += 1) {
            const s = slacks(A, b, point);
            if (s.some(value => value <= 0)) throw new Error("Newton iterate left the feasible interior.");

            let g0 = t * c[0];
            let g1 = t * c[1];
            let h00 = 0;
            let h01 = 0;
            let h11 = 0;

            for (let i = 0; i < A.length; i += 1) {
                const [a0, a1] = A[i];
                const inv = 1 / s[i];
                const inv2 = inv * inv;
                g0 += a0 * inv;
                g1 += a1 * inv;
                h00 += a0 * a0 * inv2;
                h01 += a0 * a1 * inv2;
                h11 += a1 * a1 * inv2;
            }

            const det = h00 * h11 - h01 * h01;
            if (!(det > 1e-14)) throw new Error("Barrier Hessian is singular at the current iterate.");

            const dx0 = (-h11 * g0 + h01 * g1) / det;
            const dx1 = (h01 * g0 - h00 * g1) / det;
            const decrement2 = -(g0 * dx0 + g1 * dx1);
            if (decrement2 / 2 <= 1e-10) break;

            let step = 1;
            while (step > 1e-12) {
                const candidate = [point[0] + step * dx0, point[1] + step * dx1];
                if (slacks(A, b, candidate).every(value => value > 0)) {
                    const f0 = objective(A, b, point, t);
                    const f1 = objective(A, b, candidate, t);
                    const directional = g0 * dx0 + g1 * dx1;
                    if (Number.isFinite(f1) && f1 <= f0 + 0.01 * step * directional) {
                        point = candidate;
                        break;
                    }
                }
                step *= 0.5;
            }

            if (step <= 1e-12) throw new Error("Backtracking could not find a strictly feasible Newton step.");
        }

        return { point, iterations };
    }

    function feasibleVertices(spec) {
        const vertices = [];
        for (let i = 0; i < spec.A.length; i += 1) {
            for (let j = i + 1; j < spec.A.length; j += 1) {
                const [a, b] = [spec.A[i], spec.A[j]];
                const det = a[0] * b[1] - a[1] * b[0];
                if (Math.abs(det) < 1e-12) continue;
                const px = (spec.b[i] * b[1] - a[1] * spec.b[j]) / det;
                const py = (a[0] * spec.b[j] - spec.b[i] * b[0]) / det;
                if (slacks(spec.A, spec.b, [px, py]).every(value => value >= -1e-9)) {
                    vertices.push([px, py]);
                }
            }
        }
        const centroid = [
            d3.mean(vertices, p => p[0]) ?? 0,
            d3.mean(vertices, p => p[1]) ?? 0,
        ];
        return vertices.sort((p, q) =>
            Math.atan2(p[1] - centroid[1], p[0] - centroid[0]) -
            Math.atan2(q[1] - centroid[1], q[0] - centroid[0])
        );
    }

    function contourData(spec, t, n = 70) {
        const [lo, hi] = spec.domain;
        const values = [];
        const finite = [];
        for (let row = 0; row < n; row += 1) {
            const py = hi - (row / (n - 1)) * (hi - lo);
            for (let col = 0; col < n; col += 1) {
                const px = lo + (col / (n - 1)) * (hi - lo);
                const value = objective(spec.A, spec.b, [px, py], t);
                values.push(value);
                if (Number.isFinite(value)) finite.push(value);
            }
        }
        finite.sort((a, b) => a - b);
        if (finite.length < 2) return { values, thresholds: [], n };
        const quantiles = [0.05, 0.12, 0.22, 0.35, 0.5, 0.68, 0.84, 0.95];
        const thresholds = quantiles.map(q => d3.quantileSorted(finite, q)).filter(Number.isFinite);
        return { values, thresholds, n };
    }

    function update() {
        const t = 10 ** Number(tSlider.value);
        tValDisplay.textContent = t.toExponential(1);
        const spec = sets[setSelect.value];
        x.domain(spec.domain);
        y.domain(spec.domain);
        xAxis.call(d3.axisBottom(x));
        yAxis.call(d3.axisLeft(y));
        visGroup.selectAll("*").remove();

        try {
            const polygon = feasibleVertices(spec);
            visGroup.append("path")
                .datum(polygon)
                .attr("d", d3.line().x(d => x(d[0])).y(d => y(d[1])) + "Z")
                .attr("fill", "var(--color-primary-light)")
                .attr("opacity", 0.45)
                .attr("stroke", "var(--color-primary)")
                .attr("stroke-width", 1.5);

            const contour = contourData(spec, t);
            if (contour.thresholds.length) {
                const transform = d3.geoTransform({
                    point(px, py) {
                        this.stream.point(px * width / (contour.n - 1), py * height / (contour.n - 1));
                    },
                });
                const path = d3.geoPath(transform);
                const contours = d3.contours()
                    .size([contour.n, contour.n])
                    .thresholds(contour.thresholds)(contour.values);
                visGroup.append("g")
                    .attr("opacity", 0.7)
                    .selectAll("path")
                    .data(contours)
                    .join("path")
                    .attr("d", path)
                    .attr("fill", "none")
                    .attr("stroke", "var(--color-surface-1)")
                    .attr("stroke-width", 1);
            }

            const solution = newtonMinimize(spec, t);
            visGroup.append("circle")
                .attr("cx", x(solution.point[0]))
                .attr("cy", y(solution.point[1]))
                .attr("r", 5.5)
                .attr("fill", "var(--color-accent)")
                .attr("stroke", "white")
                .attr("stroke-width", 1.5);

            const cEnd = [-c[0] * 0.2, -c[1] * 0.2];
            visGroup.append("line")
                .attr("x1", x(0)).attr("y1", y(0))
                .attr("x2", x(cEnd[0])).attr("y2", y(cEnd[1]))
                .attr("stroke", "var(--color-danger)")
                .attr("stroke-width", 3)
                .attr("marker-end", `url(#arrow-c-${containerId})`);

            visGroup.append("circle")
                .attr("cx", x(cEnd[0])).attr("cy", y(cEnd[1]))
                .attr("r", 9)
                .attr("fill", "transparent")
                .style("cursor", "move")
                .call(d3.drag().on("drag", event => {
                    const end = [x.invert(event.x), y.invert(event.y)];
                    const norm = Math.hypot(end[0], end[1]);
                    if (norm > 1e-8) {
                        c = [-end[0] / norm, -end[1] / norm];
                        update();
                    }
                }))
                .call(keyboardNudge("Objective direction", (dx, dy) => {
                    const end = [-c[0] + dx, -c[1] + dy];
                    const norm = Math.hypot(end[0], end[1]);
                    if (norm > 1e-8) c = [-end[0] / norm, -end[1] / norm];
                    update();
                }, { step: 0.08 }));

            status.textContent = `Barrier minimizer x(t)=(${solution.point[0].toFixed(4)}, ${solution.point[1].toFixed(4)}); Newton iterations: ${solution.iterations}.`;
        } catch (error) {
            status.textContent = `Barrier solve failed: ${error.message}`;
        }
    }

    tSlider.addEventListener("input", update);
    setSelect.addEventListener("change", update);
    installWidgetAccessibility(container);
    update();
}
