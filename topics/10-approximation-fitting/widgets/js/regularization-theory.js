/**
 * Widget: Regularization Geometry Visualizer
 *
 * Shows the Euclidean least-squares projection onto L1, L2, and Elastic-Net
 * constraint sets. Because the objective contours are circles centered at the
 * unconstrained least-squares minimizer, these projections are the constrained
 * optima for the displayed quadratic objective.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export function initRegularizationTheoryTool(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="reg-theory-widget">
            <div class="widget-controls">
                <label for="reg-geo-type">Regularization:</label>
                <select id="reg-geo-type">
                    <option value="L1">L1 (Lasso)</option>
                    <option value="L2">L2 (Ridge)</option>
                    <option value="ElasticNet">Elastic Net</option>
                </select>
                <label for="reg-geo-t">Constraint size (t):</label>
                <input type="range" id="reg-geo-t" min="0.1" max="4" step="0.1" value="1.5">
            </div>
            <div class="widget-canvas-container"></div>
            <div id="norm-equation" class="widget-output" aria-live="polite"></div>
            <p class="widget-instructions">Drag the blue unconstrained minimizer. The green point is its exact Euclidean projection onto the selected regularization ball.</p>
        </div>
    `;

    const typeSelect = container.querySelector("#reg-geo-type");
    const normEquation = container.querySelector("#norm-equation");
    const tSlider = container.querySelector("#reg-geo-t");
    const plotContainer = container.querySelector(".widget-canvas-container");

    let wLs = { x: 1, y: 1.8 };
    const elasticAlpha = 0.5;
    const margin = { top: 20, right: 20, bottom: 40, left: 40 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 400 - margin.top - margin.bottom;

    const svg = d3.select(plotContainer).append("svg")
        .attr("width", "100%")
        .attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .append("g")
        .attr("transform", `translate(${margin.left},${margin.top})`);

    const x = d3.scaleLinear().domain([-3, 3]).range([0, width]);
    const y = d3.scaleLinear().domain([-3, 3]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));

    const contourGroup = svg.append("g");
    const constraintPath = svg.append("path")
        .attr("fill", "var(--color-primary-light)")
        .attr("fill-opacity", 0.45)
        .attr("stroke", "var(--color-primary)")
        .attr("stroke-width", 2);
    const projectionLine = svg.append("line")
        .attr("stroke", "var(--color-text-muted)")
        .attr("stroke-dasharray", "3 3");
    const lsCenter = svg.append("circle")
        .attr("r", 7)
        .attr("fill", "var(--color-accent)")
        .style("cursor", "move");
    const solutionPoint = svg.append("circle")
        .attr("r", 6)
        .attr("fill", "var(--color-success)");

    lsCenter.call(d3.drag().on("drag", event => {
        const [mx, my] = d3.pointer(event, svg.node());
        wLs.x = Math.max(-3, Math.min(3, x.invert(mx)));
        wLs.y = Math.max(-3, Math.min(3, y.invert(my)));
        update();
    })).call(keyboardNudge("Unconstrained least-squares point", (dx, dy) => {
        wLs.x = Math.max(-3, Math.min(3, wLs.x + dx));
        wLs.y = Math.max(-3, Math.min(3, wLs.y + dy));
        update();
    }, { step: 0.1 }));

    function l1Value(v) {
        return Math.abs(v[0]) + Math.abs(v[1]);
    }

    function l2Value(v) {
        return Math.hypot(v[0], v[1]);
    }

    function elasticValue(v) {
        const l2 = l2Value(v);
        return elasticAlpha * l1Value(v) + (1 - elasticAlpha) * l2 * l2;
    }

    function projectL1Ball(v, radius) {
        if (l1Value(v) <= radius) return [...v];
        const sorted = v.map(Math.abs).sort((a, b) => b - a);
        let cumulative = 0;
        let theta = 0;
        for (let j = 0; j < sorted.length; j += 1) {
            cumulative += sorted[j];
            const candidate = (cumulative - radius) / (j + 1);
            if (sorted[j] > candidate) theta = candidate;
        }
        return v.map(value => Math.sign(value) * Math.max(Math.abs(value) - theta, 0));
    }

    function projectL2Ball(v, radius) {
        const norm = l2Value(v);
        if (norm <= radius || norm <= 1e-15) return [...v];
        const scale = radius / norm;
        return [v[0] * scale, v[1] * scale];
    }

    function projectElasticBall(v, radius) {
        if (elasticValue(v) <= radius) return [...v];
        const beta = 1 - elasticAlpha;
        const atLambda = lambda => {
            const denom = 1 + 2 * lambda * beta;
            return v.map(value => Math.sign(value) * Math.max(Math.abs(value) - lambda * elasticAlpha, 0) / denom);
        };
        let lo = 0;
        let hi = 1;
        while (elasticValue(atLambda(hi)) > radius && hi < 1e10) hi *= 2;
        for (let iter = 0; iter < 90; iter += 1) {
            const mid = (lo + hi) / 2;
            if (elasticValue(atLambda(mid)) > radius) lo = mid;
            else hi = mid;
        }
        return atLambda(hi);
    }

    function elasticBoundary(radius) {
        const beta = 1 - elasticAlpha;
        return d3.range(0, 2 * Math.PI + 0.04, 0.04).map(angle => {
            const ux = Math.cos(angle);
            const uy = Math.sin(angle);
            const linear = elasticAlpha * (Math.abs(ux) + Math.abs(uy));
            const r = beta > 0
                ? (-linear + Math.sqrt(linear * linear + 4 * beta * radius)) / (2 * beta)
                : radius / Math.max(linear, 1e-12);
            return [r * ux, r * uy];
        });
    }

    function update() {
        const t = Number(tSlider.value);
        const type = typeSelect.value;
        const center = [wLs.x, wLs.y];

        const contours = d3.range(0.2, 5, 0.4).map(r =>
            d3.range(0, 2 * Math.PI + 0.08, 0.08).map(angle => [wLs.x + r * Math.cos(angle), wLs.y + r * Math.sin(angle)])
        );
        contourGroup.selectAll("path").data(contours).join("path")
            .attr("d", d3.line().x(d => x(d[0])).y(d => y(d[1])))
            .attr("stroke", "var(--color-surface-1)")
            .attr("fill", "none");
        lsCenter.attr("cx", x(wLs.x)).attr("cy", y(wLs.y));

        let boundaryPoints;
        let solution;
        let equation;
        let residual;

        if (type === "L1") {
            boundaryPoints = [[t, 0], [0, t], [-t, 0], [0, -t]];
            solution = projectL1Ball(center, t);
            residual = l1Value(solution) - t;
            equation = `L1 ball: \\(||w||_1 = |w_1|+|w_2| \\le ${t.toFixed(1)}\\)`;
        } else if (type === "L2") {
            boundaryPoints = d3.range(0, 2 * Math.PI + 0.06, 0.06).map(angle => [t * Math.cos(angle), t * Math.sin(angle)]);
            solution = projectL2Ball(center, t);
            residual = l2Value(solution) - t;
            equation = `L2 ball: \\(||w||_2 \\le ${t.toFixed(1)}\\)`;
        } else {
            boundaryPoints = elasticBoundary(t);
            solution = projectElasticBall(center, t);
            residual = elasticValue(solution) - t;
            equation = `Elastic Net (\\(\\alpha=${elasticAlpha}\\)): \\(\\alpha||w||_1+(1-\\alpha)||w||_2^2 \\le ${t.toFixed(1)}\\)`;
        }

        constraintPath.attr("d", d3.line().curve(d3.curveLinearClosed).x(d => x(d[0])).y(d => y(d[1]))(boundaryPoints));
        projectionLine
            .attr("x1", x(center[0])).attr("y1", y(center[1]))
            .attr("x2", x(solution[0])).attr("y2", y(solution[1]));
        solutionPoint.attr("cx", x(solution[0])).attr("cy", y(solution[1]));

        const distance = Math.hypot(solution[0] - center[0], solution[1] - center[1]);
        const onBoundary = Math.abs(residual) <= 2e-8;
        normEquation.innerHTML = `${equation}<br>Projection: \\(${solution[0].toFixed(3)}, ${solution[1].toFixed(3)}\\) · displacement ${distance.toFixed(3)}${distance > 1e-10 ? ` · boundary residual ${residual.toExponential(1)}${onBoundary ? "" : " (check)"}` : " · unconstrained minimizer already feasible"}`;
        if (globalThis.renderMathInElement) globalThis.renderMathInElement(normEquation);
    }

    typeSelect.addEventListener("change", update);
    tSlider.addEventListener("input", update);
    installWidgetAccessibility(container);
    update();
}
