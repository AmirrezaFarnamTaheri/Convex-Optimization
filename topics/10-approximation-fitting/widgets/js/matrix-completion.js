/**
 * Widget: Matrix Completion Visualizer
 *
 * Demonstrates low-rank matrix recovery with Soft-Impute style singular-value
 * shrinkage. The synthetic matrix, observation mask, and solver are seeded so
 * the same controls reproduce the same experiment.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";

export async function initMatrixCompletionVisualizer(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `<div class="widget-loading-indicator">Loading Pyodide and NumPy...</div>`;
    const pyodide = await getPyodide(["numpy"]);

    container.innerHTML = `
        <div class="matrix-completion-widget">
            <div class="canvases-container" style="display:flex;flex-wrap:wrap;gap:15px;justify-content:center;">
                <div><h5>Original</h5><canvas id="original-canvas"></canvas></div>
                <div><h5>Observed</h5><canvas id="masked-canvas"></canvas></div>
                <div><h5>Recovered</h5><canvas id="reconstructed-canvas"></canvas></div>
            </div>
            <div id="singular-value-plot" style="width:100%;height:200px;margin-top:15px;"></div>
            <div class="widget-controls" style="padding:15px;">
                <div class="control-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:15px;">
                    <div>
                        <label for="image-type-select">Matrix pattern:</label>
                        <select id="image-type-select">
                            <option value="sines">Separable sines (very low rank)</option>
                            <option value="gradient">Planar gradient (low rank)</option>
                            <option value="checkerboard">Checkerboard (structured low rank)</option>
                        </select>
                    </div>
                    <div>
                        <label for="missing-pct-slider">Missing entries: <span id="missing-pct-val">70</span>%</label>
                        <input type="range" id="missing-pct-slider" min="10" max="95" value="70">
                    </div>
                </div>
                <button id="run-completion-btn" style="margin-top:15px;">Run matrix completion</button>
            </div>
            <div id="completion-status" class="widget-output" aria-live="polite"></div>
        </div>`;

    const imageSelect = container.querySelector("#image-type-select");
    const pctSlider = container.querySelector("#missing-pct-slider");
    const pctVal = container.querySelector("#missing-pct-val");
    const runBtn = container.querySelector("#run-completion-btn");
    const statusDiv = container.querySelector("#completion-status");
    const svPlotDiv = container.querySelector("#singular-value-plot");
    const canvases = {
        original: container.querySelector("#original-canvas"),
        masked: container.querySelector("#masked-canvas"),
        reconstructed: container.querySelector("#reconstructed-canvas"),
    };

    const IMG_SIZE = 64;
    Object.values(canvases).forEach((canvas) => {
        canvas.width = IMG_SIZE;
        canvas.height = IMG_SIZE;
        canvas.style.imageRendering = "pixelated";
        canvas.style.width = "160px";
        canvas.style.height = "160px";
    });

    const pythonCode = `
import numpy as np

def _make_matrix(kind, size):
    grid = np.linspace(-np.pi, np.pi, size)
    xx, yy = np.meshgrid(grid, grid)
    if kind == "sines":
        matrix = np.sin(xx) * np.cos(yy)
    elif kind == "gradient":
        matrix = xx + yy
    else:
        matrix = np.sign(np.sin(4 * xx) * np.sin(4 * yy))
    lo, hi = float(matrix.min()), float(matrix.max())
    return 255.0 * (matrix - lo) / max(hi - lo, 1e-12)

def run_completion(kind, missing_pct, size=64):
    size = int(size)
    missing_pct = float(missing_pct)
    original = _make_matrix(kind, size)
    kind_code = {"sines": 11, "gradient": 23, "checkerboard": 37}.get(kind, 0)
    seed = 20260821 + 97 * int(round(missing_pct)) + kind_code
    rng = np.random.default_rng(seed)
    observed_mask = rng.random((size, size)) >= missing_pct / 100.0
    observed = np.where(observed_mask, original, 0.0)

    initial_sv = np.linalg.svd(observed, compute_uv=False)
    lam = 0.06 * float(initial_sv[0]) if initial_sv.size else 0.0
    X = observed.copy()
    trace = []
    iterations = 0
    for iteration in range(80):
        U, singular, Vt = np.linalg.svd(X, full_matrices=False)
        if iteration % 8 == 0:
            trace.append(singular.tolist())
        shrunk = np.maximum(singular - lam, 0.0)
        estimate = (U * shrunk) @ Vt
        X_new = np.where(observed_mask, original, estimate)
        relative_change = np.linalg.norm(X_new - X, "fro") / max(1.0, np.linalg.norm(X, "fro"))
        X = X_new
        iterations = iteration + 1
        if relative_change < 1e-6:
            break

    relative_error = np.linalg.norm(original - X, "fro") / max(1.0, np.linalg.norm(original, "fro"))
    displayed_observed = np.where(observed_mask, original, 0.0)
    return {
        "original": np.clip(original, 0, 255).astype(np.uint8).tolist(),
        "observed": np.clip(displayed_observed, 0, 255).astype(np.uint8).tolist(),
        "recovered": np.clip(X, 0, 255).astype(np.uint8).tolist(),
        "singular_trace": trace,
        "relative_error": float(relative_error),
        "lambda": float(lam),
        "iterations": int(iterations),
        "observed_fraction": float(observed_mask.mean()),
    }
`;
    await pyodide.runPythonAsync(pythonCode);
    const runCompletionPy = pyodide.globals.get("run_completion");

    function drawImage(canvas, matrix) {
        const ctx = canvas.getContext("2d");
        const imageData = ctx.createImageData(IMG_SIZE, IMG_SIZE);
        for (let row = 0; row < IMG_SIZE; row += 1) {
            for (let col = 0; col < IMG_SIZE; col += 1) {
                const value = matrix[row][col];
                const index = (row * IMG_SIZE + col) * 4;
                imageData.data[index] = value;
                imageData.data[index + 1] = value;
                imageData.data[index + 2] = value;
                imageData.data[index + 3] = 255;
            }
        }
        ctx.putImageData(imageData, 0, 0);
    }

    function plotSingularValues(trace) {
        svPlotDiv.innerHTML = "";
        if (!trace.length || !trace[0].length) return;
        const margin = { top: 20, right: 20, bottom: 38, left: 54 };
        const outerWidth = Math.max(320, svPlotDiv.clientWidth || 520);
        const outerHeight = Math.max(180, svPlotDiv.clientHeight || 200);
        const width = outerWidth - margin.left - margin.right;
        const height = outerHeight - margin.top - margin.bottom;
        const positive = trace.flat().filter((value) => value > 0);
        const maxSv = d3.max(positive) || 1;
        const minSv = Math.max(d3.min(positive) || 1e-3, maxSv * 1e-6, 1e-6);

        const svg = d3.select(svPlotDiv).append("svg")
            .attr("width", "100%").attr("height", outerHeight)
            .attr("viewBox", `0 0 ${outerWidth} ${outerHeight}`)
            .append("g").attr("transform", `translate(${margin.left},${margin.top})`);
        const x = d3.scaleLinear().domain([1, trace[0].length]).range([0, width]);
        const y = d3.scaleLog().domain([minSv, maxSv]).range([height, 0]).clamp(true);
        svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x).ticks(6));
        svg.append("g").call(d3.axisLeft(y).ticks(4, ".1e"));
        const color = d3.scaleSequential(d3.interpolateCividis).domain([0, Math.max(1, trace.length - 1)]);
        trace.forEach((values, i) => {
            svg.append("path").datum(values)
                .attr("fill", "none").attr("stroke", color(i)).attr("stroke-width", 1.5)
                .attr("d", d3.line().x((_, j) => x(j + 1)).y((value) => y(Math.max(value, minSv))));
        });
    }

    async function runCompletion() {
        runBtn.disabled = true;
        statusDiv.textContent = "Running singular-value shrinkage...";
        const missingPct = Number(pctSlider.value);
        pctVal.textContent = String(missingPct);
        try {
            const proxy = await runCompletionPy(imageSelect.value, missingPct, IMG_SIZE);
            const result = proxy.toJs({ create_proxies: false });
            proxy.destroy();
            drawImage(canvases.original, result.original);
            drawImage(canvases.masked, result.observed);
            drawImage(canvases.reconstructed, result.recovered);
            plotSingularValues(result.singular_trace);
            statusDiv.innerHTML = `Observed ${(100 * result.observed_fraction).toFixed(1)}% of entries. Relative Frobenius error: <strong>${(100 * result.relative_error).toFixed(2)}%</strong>. Iterations: ${result.iterations}; threshold λ=${result.lambda.toFixed(2)}.`;
        } catch (error) {
            statusDiv.textContent = `Matrix completion failed: ${error.message}`;
        } finally {
            runBtn.disabled = false;
        }
    }

    imageSelect.addEventListener("change", runCompletion);
    pctSlider.addEventListener("input", () => { pctVal.textContent = pctSlider.value; });
    runBtn.addEventListener("click", runCompletion);
    runCompletion();
}
