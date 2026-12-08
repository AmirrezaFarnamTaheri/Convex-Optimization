/**
 * Widget: Null-Space Method Visualizer
 *
 * Solves min 1/2 (x-c)^T P (x-c) subject to [1,2]x=2 by the exact
 * one-dimensional null-space reduction. No browser Python runtime is needed.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initNullSpaceVisualizer(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="null-space-widget">
            <div class="widget-controls">
                <p><strong>Problem:</strong> min ½(x-c)ᵀP(x-c) subject to x₁+2x₂=2</p>
                <div class="control-group">
                    <label for="ns-p00-slider">P₀₀: <span id="ns-p00-val">1.0</span></label>
                    <input type="range" id="ns-p00-slider" min="0.2" max="5" step="0.1" value="1.0">
                </div>
                <div class="control-group">
                    <label for="ns-p11-slider">P₁₁: <span id="ns-p11-val">1.0</span></label>
                    <input type="range" id="ns-p11-slider" min="0.2" max="5" step="0.1" value="1.0">
                </div>
                <p>Drag the unconstrained minimum (red circle).</p>
            </div>
            <div class="widget-canvas-container"></div>
            <div id="ns-output" class="widget-output" aria-live="polite"></div>
        </div>`;

    const plotContainer = container.querySelector(".widget-canvas-container");
    const p00Slider = container.querySelector("#ns-p00-slider");
    const p11Slider = container.querySelector("#ns-p11-slider");
    const output = container.querySelector("#ns-output");
    let center = [0, 0];

    // A=[1,2], b=2. xp=A^T b / ||A||^2 and F spans null(A).
    const xParticular = [0.4, 0.8];
    const invSqrt5 = 1 / Math.sqrt(5);
    const F = [-2 * invSqrt5, invSqrt5];

    const margin = { top: 20, right: 20, bottom: 40, left: 40 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 340;
    const svg = d3.select(plotContainer).append("svg")
        .attr("width", "100%").attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .append("g").attr("transform", `translate(${margin.left},${margin.top})`);
    const x = d3.scaleLinear().domain([-3, 3]).range([0, width]);
    const y = d3.scaleLinear().domain([-3, 3]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));
    const visGroup = svg.append("g");

    const defs = svg.append("defs");
    const markers = [
        ["orange", "orange"],
        ["accent", "var(--color-accent)"],
        ["success", "var(--color-success)"],
    ];
    markers.forEach(([id, color]) => {
        defs.append("marker").attr("id", `arrow-${id}`).attr("viewBox", "0 -5 10 10")
            .attr("refX", 10).attr("refY", 0).attr("markerWidth", 6).attr("markerHeight", 6).attr("orient", "auto")
            .append("path").attr("d", "M0,-5L10,0L0,5").attr("fill", color);
    });

    function solve(p00, p11) {
        const pxMinusC = [xParticular[0] - center[0], xParticular[1] - center[1]];
        const pHat = p00 * F[0] ** 2 + p11 * F[1] ** 2;
        const qHat = F[0] * p00 * pxMinusC[0] + F[1] * p11 * pxMinusC[1];
        const z = -qHat / pHat;
        const zF = [F[0] * z, F[1] * z];
        return {
            z,
            zF,
            xStar: [xParticular[0] + zF[0], xParticular[1] + zF[1]],
            pHat,
        };
    }

    function contourValues(p00, p11, n = 60) {
        const values = [];
        for (let j = 0; j < n; j += 1) {
            const yy = 3 - 6 * j / (n - 1);
            for (let i = 0; i < n; i += 1) {
                const xx = -3 + 6 * i / (n - 1);
                values.push(0.5 * (p00 * (xx - center[0]) ** 2 + p11 * (yy - center[1]) ** 2));
            }
        }
        return { values, n };
    }

    function update() {
        const p00 = Number(p00Slider.value);
        const p11 = Number(p11Slider.value);
        container.querySelector("#ns-p00-val").textContent = p00.toFixed(1);
        container.querySelector("#ns-p11-val").textContent = p11.toFixed(1);
        const solution = solve(p00, p11);
        visGroup.selectAll("*").remove();

        const { values, n } = contourValues(p00, p11);
        // d3.ticks is not part of the vendored d3 subset this course ships, so build the
        // thresholds from primitives that are (d3.max / d3.range were verified exported).
        const topValue = d3.max(values) || 1;
        const thresholds = d3.range(1, 10).map(k => topValue * k / 10);
        const contours = d3.contours().size([n, n]).thresholds(thresholds)(values);
        const transform = d3.geoTransform({
            point(i, j) {
                this.stream.point(i * width / (n - 1), j * height / (n - 1));
            },
        });
        visGroup.append("g").selectAll("path").data(contours).join("path")
            .attr("d", d3.geoPath(transform))
            .attr("fill", "none").attr("stroke", "var(--color-surface-1)").attr("stroke-width", 0.6);

        const p1 = [-3, (2 - (-3)) / 2];
        const p2 = [3, (2 - 3) / 2];
        visGroup.append("line")
            .attr("x1", x(p1[0])).attr("y1", y(p1[1])).attr("x2", x(p2[0])).attr("y2", y(p2[1]))
            .attr("stroke", "var(--color-primary)").attr("stroke-width", 2);

        visGroup.append("line").attr("x1", x(0)).attr("y1", y(0)).attr("x2", x(xParticular[0])).attr("y2", y(xParticular[1]))
            .attr("stroke", "orange").attr("stroke-width", 2).attr("marker-end", "url(#arrow-orange)").append("title").text("particular feasible point x_p");
        visGroup.append("line").attr("x1", x(xParticular[0])).attr("y1", y(xParticular[1]))
            .attr("x2", x(solution.xStar[0])).attr("y2", y(solution.xStar[1]))
            .attr("stroke", "var(--color-accent)").attr("stroke-width", 2).attr("marker-end", "url(#arrow-accent)").append("title").text("null-space displacement Fz*");
        visGroup.append("line").attr("x1", x(0)).attr("y1", y(0)).attr("x2", x(solution.xStar[0])).attr("y2", y(solution.xStar[1]))
            .attr("stroke", "var(--color-success)").attr("stroke-width", 3).attr("marker-end", "url(#arrow-success)").append("title").text("constrained optimum x*");

        visGroup.append("circle").attr("cx", x(center[0])).attr("cy", y(center[1])).attr("r", 7)
            .attr("fill", "var(--color-danger)").style("cursor", "move")
            .call(d3.drag().on("drag", (event) => {
                center = [x.invert(event.x), y.invert(event.y)];
                update();
            }))
            .call(keyboardNudge("Quadratic center", (dx, dy) => { center = [center[0] + dx, center[1] + dy]; update(); }, { step: 0.1 }));
        visGroup.append("circle").attr("cx", x(solution.xStar[0])).attr("cy", y(solution.xStar[1])).attr("r", 5).attr("fill", "var(--color-success)");

        output.textContent = `Reduced Hessian FᵀPF=${solution.pHat.toFixed(3)}; z*=${solution.z.toFixed(3)}; x*=(${solution.xStar[0].toFixed(3)}, ${solution.xStar[1].toFixed(3)}).`;
    }

    [p00Slider, p11Slider].forEach((slider) => slider.addEventListener("input", update));
    installWidgetAccessibility(container);
    update();
}
