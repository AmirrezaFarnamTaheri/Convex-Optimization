/**
 * Widget: Operations Preserving Convexity
 *
 * Description: Interactively demonstrates how convexity is preserved under operations
 *              like non-negative weighted sums, composition with affine maps, pointwise
 *              maximum, and general composition f(g(x)).
 *
 * The composition case reports what the composition rule actually licenses: it warns
 * whenever the outer function is not monotone on the range the inner function takes,
 * because then the rule says nothing and convexity has to be checked directly.
 *
 * CANONICAL COPY: this file is the single source for lectures 05 and 06.
 * `topics/06-convex-functions-advanced/widgets/js/operations-preserving.js`
 * re-exports it; edit here only.
 *
 * Version: 3.2.0
 */
import {
    createManagedResizeObserver,
    installWidgetAccessibility
} from "../../../../static/js/widget-a11y.js";
import * as d3 from "../../../../static/lib/d3/d3.esm.js";

export function initOperationsPreserving(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // --- WIDGET LAYOUT ---
    container.innerHTML = `
        <div class="widget-container">
             <div class="widget-canvas-container" style="height: 350px;"></div>
            <div class="widget-controls">
                <div class="widget-control-group">
                    <label class="widget-label" for="op-preserving-select">Operation</label>
                    <select id="op-preserving-select" class="widget-select">
                         <option value="sum">Non-negative Weighted Sum</option>
                         <option value="affine">Composition with Affine Map</option>
                         <option value="max">Pointwise Maximum</option>
                         <option value="composition">General Composition f(g(x))</option>
                    </select>
                </div>
                 <div class="widget-control-group" id="op-specific-controls" style="flex: 2; flex-direction: row; gap: 16px;"></div>
            </div>

            <div id="legend-output" class="widget-output" role="status" aria-live="polite"></div>
        </div>
    `;

    const opSelect = container.querySelector("#op-preserving-select");
    const controlsContainer = container.querySelector("#op-specific-controls");
    const plotContainer = container.querySelector(".widget-canvas-container");
    const legendOutput = container.querySelector("#legend-output");

    let svg, x, y;
    const funcs = {
        f1: x => x**2 - 1,
        f2: x => Math.exp(0.6 * x),
        f3: x => Math.abs(x) - 1
    };

    function setupChart() {
        plotContainer.innerHTML = '';
        const margin = { top: 20, right: 20, bottom: 30, left: 40 };
        const width = plotContainer.clientWidth - margin.left - margin.right;
        const height = plotContainer.clientHeight - margin.top - margin.bottom;

        // Zero-size container => the panel is hidden or collapsed at load; drawing
        // anyway yields invalid negative SVG dimensions. Redraw on resize instead.
        if (width <= 0 || height <= 0) return;

        svg = d3.select(plotContainer).append("svg")
            .attr("class", "widget-svg")
            .attr("width", "100%").attr("height", "100%")
            .attr("viewBox", `0 0 ${plotContainer.clientWidth} ${plotContainer.clientHeight}`)
            .append("g").attr("transform", `translate(${margin.left},${margin.top})`);

        x = d3.scaleLinear().domain([-3, 3]).range([0, width]);
        y = d3.scaleLinear().domain([-2, 8]).range([height, 0]);

        // Grid
        svg.append("g").attr("class", "grid-line").call(d3.axisBottom(x).ticks(10).tickSize(-height).tickFormat(""));
        svg.append("g").attr("class", "grid-line").call(d3.axisLeft(y).ticks(10).tickSize(-width).tickFormat(""));

        // Axes
        svg.append("g").attr("class", "axis").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x).ticks(5));
        svg.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(5));

        // Paths
        svg.append("path").attr("class", "path1").attr("fill", "none").attr("stroke", "var(--color-primary)").attr("stroke-width", 2).attr("stroke-dasharray", "5,5");
        svg.append("path").attr("class", "path2").attr("fill", "none").attr("stroke", "var(--color-accent)").attr("stroke-width", 2).attr("stroke-dasharray", "5,5");
        svg.append("path").attr("class", "result-path").attr("fill", "none").attr("stroke", "var(--color-success)").attr("stroke-width", 4).attr("opacity", 0.9);
    }

    /**
     * Classify the monotonicity of `fn` on the closed interval [lo, hi] by sampling.
     * Returns "nondecreasing", "nonincreasing" or "neither".
     */
    function monotonicityOn(fn, lo, hi) {
        const samples = 201;
        const span = hi - lo;
        const scale = Math.max(1, Math.abs(lo), Math.abs(hi));
        const tol = 1e-9 * scale;
        let increasing = true;
        let decreasing = true;
        let previous = fn(lo);
        for (let i = 1; i <= samples; i += 1) {
            const value = fn(lo + span * i / samples);
            if (value < previous - tol) increasing = false;
            if (value > previous + tol) decreasing = false;
            previous = value;
        }
        if (increasing && decreasing) return "constant";
        if (increasing) return "nondecreasing";
        if (decreasing) return "nonincreasing";
        return "neither";
    }

    /** Discrete convexity test on a uniform grid of function values. */
    function sampledCurvature(values) {
        const scale = Math.max(1, ...values.map(v => Math.abs(v)));
        const tol = 1e-6 * scale;
        const convexViolations = [];
        const concaveViolations = [];
        for (let i = 1; i < values.length - 1; i += 1) {
            const second = values[i + 1] - 2 * values[i] + values[i - 1];
            if (second < -tol) convexViolations.push(i);
            if (second > tol) concaveViolations.push(i);
        }
        if (!convexViolations.length) return "convex";
        if (!concaveViolations.length) return "concave";
        return "neither";
    }

    function update() {
        const operation = opSelect.value;
        controlsContainer.innerHTML = '';

        const data = d3.range(-3, 3.1, 0.1);
        const line = d3.line().x(d => x(d.x)).y(d => y(d.y));

        if (operation === 'sum') {
            // Controls
            const w1Div = document.createElement('div');
            w1Div.style.flex = "1";
            w1Div.innerHTML = `<label class="widget-label" for="w1">w₁: <span id="w1-val" class="widget-value-display">1.0</span></label><input type="range" id="w1" min="0" max="2" step="0.1" value="1" class="widget-slider">`;

            const w2Div = document.createElement('div');
            w2Div.style.flex = "1";
            w2Div.innerHTML = `<label class="widget-label" for="w2">w₂: <span id="w2-val" class="widget-value-display">1.0</span></label><input type="range" id="w2" min="0" max="2" step="0.1" value="1" class="widget-slider">`;

            controlsContainer.appendChild(w1Div);
            controlsContainer.appendChild(w2Div);

            const w1Input = w1Div.querySelector("input");
            const w2Input = w2Div.querySelector("input");
            const w1Val = w1Div.querySelector("span");
            const w2Val = w2Div.querySelector("span");

            const drawSum = () => {
                const w1 = parseFloat(w1Input.value);
                const w2 = parseFloat(w2Input.value);
                w1Val.textContent = w1.toFixed(1);
                w2Val.textContent = w2.toFixed(1);

                svg.select(".path1").style("display", null).datum(data.map(d => ({ x: d, y: funcs.f1(d) }))).attr("d", line);
                svg.select(".path2").style("display", null).datum(data.map(d => ({ x: d, y: funcs.f2(d) }))).attr("d", line);

                // Result
                svg.select(".result-path").datum(data.map(d => ({ x: d, y: w1 * funcs.f1(d) + w2 * funcs.f2(d) }))).attr("d", line);

                legendOutput.innerHTML = `
                    <div style="display: flex; gap: 16px; align-items: center; justify-content: center;">
                        <div style="color: var(--color-primary);">f₁(x) = x²-1</div>
                        <div style="color: var(--color-accent);">f₂(x) = e⁰·⁶ˣ</div>
                    </div>
                    <div style="text-align: center; margin-top: 6px;">
                        <div style="color: var(--color-success); font-weight: bold;">h(x) = ${w1.toFixed(1)}f₁ + ${w2.toFixed(1)}f₂</div>
                        <div style="font-size: 0.8rem; color: var(--color-text-muted);">Weighted sum is convex if w₁, w₂ ≥ 0.</div>
                    </div>
                `;
            };

            w1Input.oninput = drawSum;
            w2Input.oninput = drawSum;
            drawSum();

        } else if (operation === 'affine') {
            const aDiv = document.createElement('div');
            aDiv.style.flex = "1";
            aDiv.innerHTML = `<label class="widget-label" for="a">Scale a: <span id="a-val" class="widget-value-display">1.0</span></label><input type="range" id="a" min="-2" max="2" step="0.1" value="1" class="widget-slider">`;

            const bDiv = document.createElement('div');
            bDiv.style.flex = "1";
            bDiv.innerHTML = `<label class="widget-label" for="b">Shift b: <span id="b-val" class="widget-value-display">0.0</span></label><input type="range" id="b" min="-2" max="2" step="0.1" value="0" class="widget-slider">`;

            controlsContainer.appendChild(aDiv);
            controlsContainer.appendChild(bDiv);

            const aInput = aDiv.querySelector("input");
            const bInput = bDiv.querySelector("input");
            const aVal = aDiv.querySelector("span");
            const bVal = bDiv.querySelector("span");

            const drawAffine = () => {
                const a = parseFloat(aInput.value);
                const b = parseFloat(bInput.value);
                aVal.textContent = a.toFixed(1);
                bVal.textContent = b.toFixed(1);

                svg.select(".path1").style("display", null).datum(data.map(d => ({ x: d, y: funcs.f1(d) }))).attr("d", line);
                svg.select(".path2").style("display", "none");

                // Result: f(ax+b)
                svg.select(".result-path").datum(data.map(d => ({ x: d, y: funcs.f1(a * d + b) }))).attr("d", line);

                legendOutput.innerHTML = `
                    <div style="text-align: center;">
                        <div style="color: var(--color-primary);">f(z) = z²-1</div>
                        <div style="color: var(--color-success); font-weight: bold; margin-top: 4px;">g(x) = f(${a.toFixed(1)}x + ${b.toFixed(1)})</div>
                        <div style="font-size: 0.8rem; color: var(--color-text-muted);">Composition with an affine map preserves convexity for any a and b.</div>
                    </div>
                `;
            };
            aInput.oninput = drawAffine;
            bInput.oninput = drawAffine;
            drawAffine();
        } else if (operation === 'max') {
             controlsContainer.innerHTML = `<div class="widget-label" style="align-self: center; color: var(--color-text-muted);">Comparing f₁(x) and f₃(x)</div>`;

             const drawMax = () => {
                svg.select(".path1").style("display", null).datum(data.map(d => ({ x: d, y: funcs.f1(d) }))).attr("d", line);
                svg.select(".path2").style("display", null).datum(data.map(d => ({ x: d, y: funcs.f3(d) }))).attr("d", line);

                svg.select(".result-path").datum(data.map(d => ({ x: d, y: Math.max(funcs.f1(d), funcs.f3(d)) }))).attr("d", line);

                legendOutput.innerHTML = `
                    <div style="display: flex; gap: 16px; align-items: center; justify-content: center;">
                        <div style="color: var(--color-primary);">f₁(x) = x²-1</div>
                        <div style="color: var(--color-accent);">f₃(x) = |x|-1</div>
                    </div>
                    <div style="text-align: center; margin-top: 6px;">
                        <div style="color: var(--color-success); font-weight: bold;">h(x) = max(f₁, f₃)</div>
                        <div style="font-size: 0.8rem; color: var(--color-text-muted);">Pointwise maximum preserves convexity.</div>
                    </div>
                `;
             }
             drawMax();
        } else if (operation === 'composition') {
             // Interactive composition: h(x) = f(g(x))
             // Rule: convex f non-decreasing ∘ convex g ⟹ convex; the rule says
             // nothing when f is not monotone on the range of g.
             controlsContainer.innerHTML = `
                <div style="display:flex; flex-direction:column; gap:8px; width:100%;">
                    <label class="widget-label" for="comp-f">Outer f(u):</label>
                    <select id="comp-f" class="widget-select-sm" style="background:var(--bg-surface-3); border:1px solid var(--border-subtle); color:var(--text-primary);"><option value="exp">eᵘ (Convex, Increasing)</option><option value="sq">u² (Convex, Not Monotone)</option><option value="log">−log(u) (Convex, Decreasing)</option></select>
                    <label class="widget-label" for="comp-g">Inner g(x):</label>
                    <select id="comp-g" class="widget-select-sm" style="background:var(--bg-surface-3); border:1px solid var(--border-subtle); color:var(--text-primary);"><option value="convex">x²-1 (Convex)</option><option value="linear">x-1 (Convex)</option></select>
                </div>
             `;

             const fSelect = controlsContainer.querySelector('#comp-f');
             const gSelect = controlsContainer.querySelector('#comp-g');

             const drawComp = () => {
                 const fType = fSelect.value;
                 const gType = gSelect.value;

                 let outerF, outerName, outerProp;
                 if (fType === 'exp') {
                     outerF = u => Math.exp(0.5 * u); // scaled for view
                     outerName = "e^(u/2)";
                     outerProp = "convex, increasing";
                 } else if (fType === 'log') {
                     outerF = u => -Math.log(Math.max(u, 0.05));
                     outerName = "−log(u)";
                     outerProp = "convex, decreasing";
                 } else {
                     outerF = u => u**2;
                     outerName = "u²";
                     outerProp = "convex, not monotone";
                 }

                 let innerG, innerName;
                 if (gType === 'convex') {
                     innerG = x => x**2 - 1;
                     innerName = "x²-1";
                 } else {
                     innerG = x => x - 1;
                     innerName = "x-1";
                 }

                 const innerValues = data.map(d => innerG(d));
                 const gMin = Math.min(...innerValues);
                 const gMax = Math.max(...innerValues);
                 const compositeValues = data.map(d => outerF(innerG(d)));

                 svg.select(".path1").style("display", null).datum(data.map(d => ({ x: d, y: innerG(d) }))).attr("d", line).attr("stroke", "var(--color-accent)");
                 svg.select(".path2").style("display", "none");

                 // Result h(x) = f(g(x))
                 svg.select(".result-path").datum(data.map(d => ({ x: d, y: outerF(innerG(d)) }))).attr("d", line);

                 // What does the composition rule actually license here?
                 const mono = monotonicityOn(outerF, gMin, gMax);
                 const shape = sampledCurvature(compositeValues);
                 let statusColor = "var(--color-success)";
                 let statusText;
                 if (mono === "nondecreasing") {
                     statusText = "Preserves convexity: f is non-decreasing on the range of g, so convex ∘ convex = convex.";
                 } else if (mono === "nonincreasing") {
                     statusColor = "var(--color-warning)";
                     statusText = "Warning: f is non-increasing on the range of g, so the composite is concave, not convex.";
                 } else if (mono === "constant") {
                     statusText = "Preserves convexity: f is constant on the range of g, so the composite is constant.";
                 } else {
                     statusColor = "var(--color-warning)";
                     statusText = `Warning: f is not monotone on the range of g (g takes values in [${gMin.toFixed(2)}, ${gMax.toFixed(2)}]), so the composition rule licenses nothing here — convexity of the composite must be checked directly.`;
                 }

                 const shapeText = shape === "convex"
                     ? "Sampled second differences over the plotted window: convex."
                     : shape === "concave"
                         ? "Sampled second differences over the plotted window: concave."
                         : "Sampled second differences over the plotted window: neither convex nor concave.";

                 legendOutput.innerHTML = `
                    <div style="display: flex; gap: 16px; align-items: center; justify-content: center;">
                        <div style="color: var(--color-accent);">Inner g(x) = ${innerName}</div>
                        <div style="color: var(--color-success);">Result h(x) = f(g(x))</div>
                    </div>
                    <div style="text-align: center; margin-top: 6px;">
                        <div style="font-weight: bold;">Outer f(u) = ${outerName} (${outerProp})</div>
                        <div style="font-size: 0.8rem; color: ${statusColor};">${statusText}</div>
                        <div style="font-size: 0.8rem; color: var(--color-text-muted);">${shapeText} Plotted window: x ∈ [−3, 3].</div>
                    </div>
                `;
             };

             fSelect.onchange = drawComp;
             gSelect.onchange = drawComp;
             drawComp();
        }
    }

    opSelect.addEventListener("change", update);
    createManagedResizeObserver(() => { setupChart(); update(); }).observe(plotContainer);
    setupChart();
    update();

    // Synthesised labels and live regions for anything the markup missed.
    installWidgetAccessibility(container);
}
