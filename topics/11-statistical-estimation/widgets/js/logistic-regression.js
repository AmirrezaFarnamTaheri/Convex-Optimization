/**
 * Widget: Logistic Regression Solver
 *
 * Description: An interactive solver for logistic regression, showing the likelihood function and convergence.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";

export async function initLogisticRegression(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="logistic-regression-widget">
            <div class="widget-controls">
                <label>Add Points for:</label>
                <select id="logreg-class-select">
                    <option value="0">Class 0</option>
                    <option value="1">Class 1</option>
                </select>
                <label>Optimizer:</label>
                <select id="optimizer-select">
                    <option value="SGD">SGD</option>
                    <option value="Adam">Adam</option>
                </select>
                <button id="logreg-train-btn">Train Model</button>
                <button id="logreg-reset-btn">Reset</button>
            </div>
            <div class="plots-container">
                <div id="logreg-boundary-plot"></div>
                <div id="logreg-likelihood-plot"></div>
            </div>
        </div>
    `;

    const classSelect = container.querySelector("#logreg-class-select");
    const trainBtn = container.querySelector("#logreg-train-btn");
    const resetBtn = container.querySelector("#logreg-reset-btn");
    const optimizerSelect = container.querySelector("#optimizer-select");
    const boundaryPlot = container.querySelector("#logreg-boundary-plot");
    const likelihoodPlot = container.querySelector("#logreg-likelihood-plot");

    let points = [];
    let animationRun = 0;

    // SVG Setup
    const margin = {top: 30, right: 20, bottom: 40, left: 50};
    const width = boundaryPlot.clientWidth - margin.left - margin.right;
    const height1 = 350 - margin.top - margin.bottom;
    const height2 = 200 - margin.top - margin.bottom;

    const svgBoundary = d3.select(boundaryPlot).append("svg").attr("width", "100%").attr("height", height1+margin.top+margin.bottom).attr("viewBox", `0 0 ${width+margin.left+margin.right} ${height1+margin.top+margin.bottom}`).append("g").attr("transform", `translate(${margin.left},${margin.top})`);
    svgBoundary.append("text").text("Decision Boundary").attr("x", width/2).attr("y", -10).attr("text-anchor", "middle");

    const svgLike = d3.select(likelihoodPlot).append("svg").attr("width", "100%").attr("height", height2+margin.top+margin.bottom).attr("viewBox", `0 0 ${width+margin.left+margin.right} ${height2+margin.top+margin.bottom}`).append("g").attr("transform", `translate(${margin.left},${margin.top})`);
    svgLike.append("text").text("Negative Log-Likelihood").attr("x", width/2).attr("y", -10).attr("text-anchor", "middle");

    const x = d3.scaleLinear().domain([-5, 5]).range([0, width]);
    const y1 = d3.scaleLinear().domain([-5, 5]).range([height1, 0]);
    svgBoundary.append("g").attr("transform", `translate(0,${height1})`).call(d3.axisBottom(x));
    svgBoundary.append("g").call(d3.axisLeft(y1));

    const pyodide = await getPyodide(["numpy"]);

    // Python code for training
    // NumPy implementation so the "Adam" option is actually Adam rather than
    // a renamed scikit-learn learning-rate schedule.
    const pythonCode = `
import json
import numpy as np

def _sigmoid(z):
    z = np.clip(z, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-z))

def _nll(Xb, y, w):
    p = np.clip(_sigmoid(Xb @ w), 1e-9, 1.0 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

def train_logistic_path(X_list, y_list, optimizer, epochs):
    X = np.asarray(X_list, dtype=float)
    y = np.asarray(y_list, dtype=float)
    if X.ndim != 2 or X.shape[0] < 2 or np.unique(y).size < 2:
        return json.dumps({"likelihoods": [], "coefs": []})
    Xb = np.column_stack([X, np.ones(X.shape[0])])
    w = np.zeros(Xb.shape[1], dtype=float)
    likelihoods, coefs = [], []
    rng = np.random.default_rng(20260821)

    if optimizer == "Adam":
        m = np.zeros_like(w)
        v = np.zeros_like(w)
        beta1, beta2, learning_rate, eps = 0.9, 0.999, 0.08, 1e-8
        for step in range(1, int(epochs) + 1):
            p = _sigmoid(Xb @ w)
            grad = Xb.T @ (p - y) / Xb.shape[0]
            m = beta1 * m + (1.0 - beta1) * grad
            v = beta2 * v + (1.0 - beta2) * (grad * grad)
            m_hat = m / (1.0 - beta1 ** step)
            v_hat = v / (1.0 - beta2 ** step)
            w -= learning_rate * m_hat / (np.sqrt(v_hat) + eps)
            likelihoods.append(_nll(Xb, y, w))
            coefs.append([float(w[0]), float(w[1]), float(w[2])])
    else:
        learning_rate = 0.08
        for _ in range(int(epochs)):
            for index in rng.permutation(Xb.shape[0]):
                xi = Xb[index]
                error = float(_sigmoid(np.array([xi @ w]))[0] - y[index])
                w -= learning_rate * error * xi
            likelihoods.append(_nll(Xb, y, w))
            coefs.append([float(w[0]), float(w[1]), float(w[2])])

    return json.dumps({"likelihoods": likelihoods, "coefs": coefs})
`;
    await pyodide.runPythonAsync(pythonCode);
    const train_logistic_path = pyodide.globals.get('train_logistic_path');

    function drawPoints() {
        svgBoundary.selectAll(".datapoint").data(points).join("circle").attr("class", "datapoint")
            .attr("cx", d=>x(d.x)).attr("cy", d=>y1(d.y)).attr("r", 5)
            .attr("fill", d=>d.class === 0 ? "var(--color-primary)" : "var(--color-accent)");
    }

    async function train() {
        if (points.length < 2 || d3.group(points, d => d.class).size < 2) return;
        trainBtn.disabled = true;

        const X = points.map(p => [p.x, p.y]);
        const y = points.map(p => p.class);
        const optimizer = optimizerSelect.value;

        const result = await train_logistic_path(X, y, optimizer, 80).then(r => JSON.parse(r));
        const n_iter = result.likelihoods.length;

        const x_like = d3.scaleLinear().domain([0, n_iter]).range([0, width]);
        const y_like = d3.scaleLinear().domain(d3.extent(result.likelihoods)).nice().range([height2, 0]);
        svgLike.selectAll("*").remove(); // Clear previous
        svgLike.append("g").attr("transform", `translate(0,${height2})`).call(d3.axisBottom(x_like));
        svgLike.append("g").call(d3.axisLeft(y_like));

        const line = d3.line().x((d,i) => x_like(i)).y(d => y_like(d));
        svgLike.append("path").datum(result.likelihoods).attr("d", line).attr("fill", "none").attr("stroke", "var(--color-success)").attr("stroke-width", 2);

        // Draw coefficient path
        const coef_x = d3.scaleLinear().domain(d3.extent(result.coefs, d => d[0])).range([0, width]);
        const coef_y = d3.scaleLinear().domain(d3.extent(result.coefs, d => d[1])).range([height2, 0]);
        svgLike.append("path").datum(result.coefs).attr("d", d3.line().x(d => coef_x(d[0])).y(d => coef_y(d[1])))
            .attr("fill", "none").attr("stroke", "var(--color-primary)").attr("stroke-width", 1).attr("opacity", 0.5);

        // Animate the parameter path without allowing stale timers to redraw after reset.
        const runId = ++animationRun;
        result.coefs.forEach((coef, i) => {
            setTimeout(() => {
                if (runId !== animationRun) return;
                const [w1, w2, b] = coef;
                svgBoundary.selectAll(".boundary").remove();
                const line = svgBoundary.append("line").attr("class", "boundary")
                    .attr("stroke", "var(--color-danger)").attr("stroke-width", 2);
                if (Math.abs(w2) > 1e-8) {
                    const yStart = (-b + 5 * w1) / w2;
                    const yEnd = (-b - 5 * w1) / w2;
                    line.attr("x1", x(-5)).attr("y1", y1(yStart)).attr("x2", x(5)).attr("y2", y1(yEnd));
                } else if (Math.abs(w1) > 1e-8) {
                    const xBoundary = -b / w1;
                    line.attr("x1", x(xBoundary)).attr("y1", y1(-5)).attr("x2", x(xBoundary)).attr("y2", y1(5));
                } else {
                    line.remove();
                }
            }, i * 12);
        });
        setTimeout(() => { if (runId === animationRun) trainBtn.disabled = false; }, result.coefs.length * 12);
    }

    svgBoundary.append("rect").attr("width", width).attr("height", height1).style("fill", "none").style("pointer-events", "all")
        .on("click", (event) => {
            const [mx, my] = d3.pointer(event, svgBoundary.node());
            points.push({x: x.invert(mx), y: y1.invert(my), class: +classSelect.value});
            drawPoints();
        });

    resetBtn.addEventListener("click", () => {
        animationRun += 1;
        trainBtn.disabled = false;
        points = [];
        svgBoundary.selectAll(".datapoint").remove();
        svgBoundary.selectAll(".boundary").remove();
        svgLike.selectAll("*").remove();
    });

    trainBtn.addEventListener("click", train);
}
