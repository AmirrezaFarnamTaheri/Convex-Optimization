/**
 * Widget: Feasible vs. Interior-Point Paths
 *
 * Compares projected gradient descent on the simplex
 *     x >= 0, y >= 0, x + y <= 1
 * with a log-barrier Newton path for the same quadratic objective.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility, motionDuration } from "../../../../static/js/widget-a11y.js";

export async function initFeasibleVsInterior(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="fvi-widget">
            <div class="widget-controls">
                <div class="control-group">
                    <label for="fvi-t0-slider">Initial barrier parameter (t₀): <span id="fvi-t0-val">1.0</span></label>
                    <input type="range" id="fvi-t0-slider" min="0.1" max="10" step="0.1" value="1">
                </div>
                <button id="fvi-reset-btn">Reset start</button>
                <div class="legend">
                    <span style="color:var(--color-primary);">―</span> Projected GD
                    <span style="color:var(--color-accent); margin-left:10px;">―</span> Barrier Newton
                </div>
            </div>
            <div class="widget-canvas-container"></div>
            <div id="fvi-status" class="widget-output" aria-live="polite"></div>
            <p class="widget-instructions">Drag the red start point. Projected GD accepts any start; the barrier path is defined only from a strictly feasible point.</p>
        </div>
    `;

    const t0Slider = container.querySelector("#fvi-t0-slider");
    const resetBtn = container.querySelector("#fvi-reset-btn");
    const plotContainer = container.querySelector(".widget-canvas-container");
    const status = container.querySelector("#fvi-status");

    let startPoint = [0.1, 0.1];
    const defaultStartPoint = [0.1, 0.1];
    const center = [2, 2];

    const margin = { top: 20, right: 20, bottom: 40, left: 40 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 400 - margin.top - margin.bottom;
    const svg = d3.select(plotContainer).append("svg")
        .attr("width", "100%")
        .attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .append("g").attr("transform", `translate(${margin.left},${margin.top})`);

    const x = d3.scaleLinear().domain([-1, 3]).range([0, width]);
    const y = d3.scaleLinear().domain([-1, 3]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));

    const contours = d3.range(0.5, 4, 0.5).map(r =>
        d3.range(0, 2 * Math.PI + 0.08, 0.08).map(a => [center[0] + r * Math.cos(a), center[1] + r * Math.sin(a)])
    );
    svg.append("g").selectAll("path").data(contours).join("path")
        .attr("d", d3.line().x(d => x(d[0])).y(d => y(d[1])))
        .attr("fill", "none").attr("stroke", "var(--color-surface-1)").attr("stroke-width", 0.5);
    const feasiblePoly = [[0, 0], [1, 0], [0, 1]];
    svg.append("path")
        .attr("d", d3.line().curve(d3.curveLinearClosed).x(d => x(d[0])).y(d => y(d[1]))(feasiblePoly))
        .attr("fill", "var(--color-primary-light)").attr("opacity", 0.3).style("pointer-events", "none");

    const pgdPath = svg.append("path").attr("fill", "none").attr("stroke", "var(--color-primary)").attr("stroke-width", 2.5);
    const ipPath = svg.append("path").attr("fill", "none").attr("stroke", "var(--color-accent)").attr("stroke-width", 2.5);
    const handleLayer = svg.append("g");

    function objective(p) {
        return (p[0] - center[0]) ** 2 + (p[1] - center[1]) ** 2;
    }

    function projectSimplexInequality(v) {
        const positive = [Math.max(v[0], 0), Math.max(v[1], 0)];
        if (positive[0] + positive[1] <= 1) return positive;
        // Projection onto {x >= 0, sum x = 1}. Sorting is exact and also
        // handles the case where one coordinate projects to zero.
        const u = [...v].sort((a, b) => b - a);
        let cumulative = 0;
        let theta = 0;
        for (let j = 0; j < u.length; j += 1) {
            cumulative += u[j];
            const candidate = (cumulative - 1) / (j + 1);
            if (u[j] > candidate) theta = candidate;
        }
        return v.map(value => Math.max(value - theta, 0));
    }

    function runProjectedGD(start) {
        const path = [[...start]];
        let p = [...start];
        const alpha = 0.2;
        for (let k = 0; k < 80; k += 1) {
            const grad = [2 * (p[0] - center[0]), 2 * (p[1] - center[1])];
            const next = projectSimplexInequality([p[0] - alpha * grad[0], p[1] - alpha * grad[1]]);
            path.push(next);
            if (Math.hypot(next[0] - p[0], next[1] - p[1]) < 1e-8) break;
            p = next;
        }
        return path;
    }

    function strictlyFeasible(p) {
        return p[0] > 0 && p[1] > 0 && p[0] + p[1] < 1;
    }

    function barrierValue(p, t) {
        const slack = 1 - p[0] - p[1];
        if (p[0] <= 0 || p[1] <= 0 || slack <= 0) return Infinity;
        return t * objective(p) - Math.log(p[0]) - Math.log(p[1]) - Math.log(slack);
    }

    function centerAt(p0, t) {
        let p = [...p0];
        let iterations = 0;
        for (; iterations < 50; iterations += 1) {
            const slack = 1 - p[0] - p[1];
            const g0 = 2 * t * (p[0] - center[0]) - 1 / p[0] + 1 / slack;
            const g1 = 2 * t * (p[1] - center[1]) - 1 / p[1] + 1 / slack;
            const common = 1 / (slack * slack);
            const h00 = 2 * t + 1 / (p[0] * p[0]) + common;
            const h11 = 2 * t + 1 / (p[1] * p[1]) + common;
            const h01 = common;
            const det = h00 * h11 - h01 * h01;
            if (!(det > 1e-15)) break;
            const dx0 = (-h11 * g0 + h01 * g1) / det;
            const dx1 = (h01 * g0 - h00 * g1) / det;
            const decrement2 = -(g0 * dx0 + g1 * dx1);
            if (decrement2 / 2 < 1e-11) break;

            let step = 1;
            const f0 = barrierValue(p, t);
            const directional = g0 * dx0 + g1 * dx1;
            while (step > 1e-12) {
                const q = [p[0] + step * dx0, p[1] + step * dx1];
                if (strictlyFeasible(q) && barrierValue(q, t) <= f0 + 0.01 * step * directional) {
                    p = q;
                    break;
                }
                step *= 0.5;
            }
            if (step <= 1e-12) break;
        }
        return { point: p, iterations };
    }

    function runBarrierPath(start, t0) {
        if (!strictlyFeasible(start)) return { path: [], newtonIterations: 0 };
        const path = [[...start]];
        let p = [...start];
        let totalIterations = 0;
        const finalT = 2000;
        for (let t = t0; t <= finalT * (1 + 1e-12); t *= 2.2) {
            const result = centerAt(p, t);
            p = result.point;
            totalIterations += result.iterations;
            path.push([...p]);
        }
        return { path, newtonIterations: totalIterations };
    }

    function animatePath(pathEl, data) {
        pathEl.datum(data).attr("d", d3.line().x(d => x(d[0])).y(d => y(d[1])));
        const node = pathEl.node();
        if (!node || data.length < 2) {
            pathEl.style("opacity", 0);
            return;
        }
        pathEl.style("opacity", 1);
        const length = node.getTotalLength();
        if (length > 0) {
            pathEl.interrupt()
                .attr("stroke-dasharray", `${length} ${length}`).attr("stroke-dashoffset", length)
                .transition().duration(motionDuration(700)).ease(d3.easeLinear).attr("stroke-dashoffset", 0);
        }
    }

    function update() {
        const t0 = Number(t0Slider.value);
        container.querySelector("#fvi-t0-val").textContent = t0.toFixed(1);
        const pgd = runProjectedGD(startPoint);
        const ip = runBarrierPath(startPoint, t0);
        animatePath(pgdPath, pgd);
        animatePath(ipPath, ip.path);

        handleLayer.selectAll("*").remove();
        handleLayer.append("circle")
            .attr("cx", x(startPoint[0])).attr("cy", y(startPoint[1]))
            .attr("r", 7).attr("fill", "var(--color-danger)").style("cursor", "move")
            .call(d3.drag().on("drag", event => {
                startPoint = [x.invert(event.x), y.invert(event.y)];
                update();
            }))
            .call(keyboardNudge("Starting point", (dx, dy) => { startPoint = [startPoint[0] + dx, startPoint[1] + dy]; update(); }, { step: 0.02 }));

        const pgdEnd = pgd[pgd.length - 1];
        if (ip.path.length) {
            const ipEnd = ip.path[ip.path.length - 1];
            status.textContent = `Projected GD → (${pgdEnd[0].toFixed(4)}, ${pgdEnd[1].toFixed(4)}). Barrier Newton → (${ipEnd[0].toFixed(4)}, ${ipEnd[1].toFixed(4)}), ${ip.newtonIterations} total Newton steps.`;
        } else {
            status.textContent = `Projected GD → (${pgdEnd[0].toFixed(4)}, ${pgdEnd[1].toFixed(4)}). The dragged start is not strictly inside x>0, y>0, x+y<1, so no barrier path is drawn.`;
        }
    }

    t0Slider.addEventListener("input", update);
    resetBtn.addEventListener("click", () => {
        startPoint = [...defaultStartPoint];
        t0Slider.value = "1";
        update();
    });
    installWidgetAccessibility(container);
    update();
}
