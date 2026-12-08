/**
 * Widget: Sparse Recovery (Lasso) Demo
 *
 * Description: Demonstrates how L1 regularization (Lasso) can recover a sparse signal
 *              from a limited number of measurements (compressed sensing).
 * Version: 2.0.0
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";
import { createManagedResizeObserver, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initSparseRecoveryDemo(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `<div class="widget-loading-indicator">Loading Pyodide...</div>`;
    const pyodide = await getPyodide(["scikit-learn"]);

    // --- WIDGET LAYOUT ---
    container.innerHTML = `
        <div class="sparse-recovery-widget">
            <div class="widget-canvas-container" style="width: 100%; height: 350px;"></div>
            <div class="widget-controls" style="padding: 15px;">
                <div class="control-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px;">
                    <div><label>Algorithm:</label><select id="algorithm-select"><option value="Lasso">Lasso (ISTA)</option><option value="OMP">OMP</option></select></div>
                    <div><label># Samples (m): <span id="samples-val">25</span></label><input type="range" id="samples-slider" min="10" max="50" value="25"></div>
                    <div><label>Sparsity (k): <span id="sparsity-val">5</span></label><input type="range" id="sparsity-slider" min="1" max="15" value="5"></div>
                    <div id="alpha-control"><label>Lasso Alpha (λ): <span id="alpha-val">0.1</span></label><input type="range" id="alpha-slider" min="0.01" max="0.5" step="0.01" value="0.1"></div>
                </div>
                <button id="run-recovery-btn" style="margin-top: 15px;">Generate New Signal & Recover</button>
                <div id="recovery-output" class="widget-output" aria-live="polite"></div>
                 <details>
                    <summary>Show Measurement Matrix (A)</summary>
                    <div id="matrix-display" style="max-height: 150px; overflow-y: auto; font-family: monospace;"></div>
                </details>
            </div>
        </div>
    `;

    const algorithmSelect = container.querySelector("#algorithm-select");
    const sliders = {
        samples: container.querySelector("#samples-slider"),
        sparsity: container.querySelector("#sparsity-slider"),
        alpha: container.querySelector("#alpha-slider"),
    };
    const vals = {
        samples: container.querySelector("#samples-val"),
        sparsity: container.querySelector("#sparsity-val"),
        alpha: container.querySelector("#alpha-val"),
    };
    const runBtn = container.querySelector("#run-recovery-btn");
    const plotContainer = container.querySelector(".widget-canvas-container");
    const matrixDisplay = container.querySelector("#matrix-display");
    const alphaControl = container.querySelector("#alpha-control");
    const recoveryOutput = container.querySelector("#recovery-output");

    let svg, x, y;
    const n_features = 50;

    // --- Pyodide (for matrix ops) & JS Lasso ---
    const pythonSetup = `
import numpy as np
from sklearn.linear_model import OrthogonalMatchingPursuit

def generate_problem(n_features, n_samples, sparsity, seed):
    rng = np.random.default_rng(int(seed))
    original_signal = np.zeros(n_features)
    non_zero_indices = rng.choice(n_features, sparsity, replace=False)
    original_signal[non_zero_indices] = rng.uniform(-1, 1, sparsity)
    A = rng.normal(size=(n_samples, n_features))
    column_norms = np.linalg.norm(A, axis=0)
    A = A / np.maximum(column_norms, 1e-12)
    y = A @ original_signal + 0.05 * rng.normal(size=n_samples)
    lipschitz = float(np.linalg.norm(A, 2) ** 2)
    return {"A": A, "y": y, "original": original_signal, "lipschitz": lipschitz}

def omp(A, y, n_nonzero_coefs):
    model = OrthogonalMatchingPursuit(n_nonzero_coefs=n_nonzero_coefs, fit_intercept=False)
    model.fit(A, y)
    return model.coef_
`;
    await pyodide.runPythonAsync(pythonSetup);
    const generate_problem = pyodide.globals.get('generate_problem');
    const omp = pyodide.globals.get('omp');

    function soft_threshold(rho, lam) { return Math.sign(rho) * Math.max(0, Math.abs(rho) - lam); }

    function lasso_ista(A, y, alpha, L, max_iter = 300) {
        const n = A[0].length;
        let x = new Array(n).fill(0);
        const step = 1 / Math.max(L, 1e-12);

        for (let i = 0; i < max_iter; i++) {
            const Ax = A.map(row => row.reduce((acc, val, j) => acc + val * x[j], 0));
            const grad = A[0].map((_, j) => A.reduce((acc, row, k) => acc + (Ax[k] - y[k]) * row[j], 0));

            const x_new = x.map((val, j) => soft_threshold(val - step * grad[j], alpha * step));

            if (d3.max(x_new.map((v, j) => Math.abs(v - x[j]))) < 1e-4) break;
            x = x_new;
        }
        return x;
    }

    function setupChart() {
        plotContainer.innerHTML = '';
        const margin = { top: 30, right: 20, bottom: 40, left: 50 };
        const width = plotContainer.clientWidth - margin.left - margin.right;
        const height = plotContainer.clientHeight - margin.top - margin.bottom;

        svg = d3.select(plotContainer).append("svg")
            .attr("width", "100%").attr("height", "100%")
            .attr("viewBox", `0 0 ${plotContainer.clientWidth} ${plotContainer.clientHeight}`)
            .append("g").attr("transform", `translate(${margin.left},${margin.top})`);

        x = d3.scaleBand().domain(d3.range(n_features)).range([0, width]).padding(0.2);
        y = d3.scaleLinear().domain([-1.2, 1.2]).range([height, 0]);

        svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x).tickValues([]));
        svg.append("g").call(d3.axisLeft(y));

        svg.append("g").attr("class", "recovered-signal");
        svg.append("g").attr("class", "original-signal");
    }

    let generation = 0;

    async function runDemo() {
        runBtn.disabled = true;
        const n_samples = +sliders.samples.value;
        const maxSparsity = Math.max(1, Math.min(15, n_samples - 1, n_features));
        sliders.sparsity.max = maxSparsity;
        if (+sliders.sparsity.value > maxSparsity) sliders.sparsity.value = maxSparsity;
        const sparsity = +sliders.sparsity.value;
        vals.sparsity.textContent = sparsity;
        const alpha = +sliders.alpha.value;
        const algorithm = algorithmSelect.value;

        alphaControl.style.display = (algorithm === 'Lasso') ? 'block' : 'none';

        const seed = 41041 + 101 * n_samples + 17 * sparsity + generation;
        generation += 1;
        const problem = await generate_problem(n_features, n_samples, sparsity, seed).then(r => r.toJs({create_proxies: false}));

        let recovered_signal;
        if (algorithm === 'Lasso') {
            recovered_signal = lasso_ista(problem.A, problem.y, alpha, problem.lipschitz);
        } else {
            recovered_signal = await omp(problem.A, problem.y, sparsity).then(r => r.toJs());
        }

        matrixDisplay.innerHTML = "A = [" + problem.A.map(row => "[" + row.map(v => v.toFixed(2)).join(', ') + "]").join('<br>') + "]";

        const barWidth = x.bandwidth();
        const drawBars = (selection, data, color) => {
            selection.selectAll("rect").data(data).join("rect")
                .attr("x", (d, i) => x(i)).attr("y", d => y(Math.max(0, d)))
                .attr("width", barWidth).attr("height", d => Math.abs(y(d) - y(0)))
                .attr("fill", color);
        };

        drawBars(svg.select(".original-signal"), problem.original, "var(--color-primary)");
        drawBars(svg.select(".recovered-signal"), recovered_signal, "var(--color-success)");

        const sqError = recovered_signal.reduce((acc, value, i) => acc + (value - problem.original[i]) ** 2, 0);
        const sqTruth = problem.original.reduce((acc, value) => acc + value ** 2, 0);
        const trueSupport = new Set(problem.original.map((v, i) => Math.abs(v) > 1e-10 ? i : -1).filter(i => i >= 0));
        const recoveredSupport = new Set(recovered_signal.map((v, i) => Math.abs(v) > 1e-2 ? i : -1).filter(i => i >= 0));
        const overlap = [...recoveredSupport].filter(i => trueSupport.has(i)).length;
        const precision = recoveredSupport.size ? overlap / recoveredSupport.size : 0;
        const recall = trueSupport.size ? overlap / trueSupport.size : 0;
        recoveryOutput.innerHTML = `<strong>${algorithm}</strong> · relative l2 error ${(Math.sqrt(sqError / Math.max(sqTruth, 1e-12)) * 100).toFixed(1)}% · support precision ${(100 * precision).toFixed(0)}% · support recall ${(100 * recall).toFixed(0)}%`;

        runBtn.disabled = false;
    }

    Object.entries(sliders).forEach(([key, slider]) => {
        slider.oninput = () => {
            if (key === "samples") {
                const maxSparsity = Math.max(1, Math.min(15, +slider.value - 1, n_features));
                sliders.sparsity.max = maxSparsity;
                if (+sliders.sparsity.value > maxSparsity) sliders.sparsity.value = maxSparsity;
                vals.sparsity.textContent = sliders.sparsity.value;
            }
            vals[key].textContent = (+slider.value).toFixed(key === 'alpha' ? 2 : 0);
        };
    });
    runBtn.onclick = runDemo;

    createManagedResizeObserver(() => { setupChart(); runDemo(); }).observe(plotContainer);
    setupChart();
    installWidgetAccessibility(container);
    runDemo();
}
