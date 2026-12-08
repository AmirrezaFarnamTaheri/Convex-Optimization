/**
 * Polynomial regression and regularization.
 *
 * The fitted objective uses standardized polynomial features so the penalty is
 * not dominated by raw x^15 scale. Lasso and Ridge share a displayed lambda:
 *   Lasso: (1/(2n)) ||y-Xb||^2 + lambda ||b||_1
 *   Ridge: (1/(2n)) ||y-Xb||^2 + (lambda/2) ||b||_2^2
 * sklearn's Ridge alpha is therefore n*lambda; sklearn's Lasso alpha is lambda.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";
import {
    createManagedResizeObserver,
    installWidgetAccessibility,
    motionDuration,
} from "../../../../static/js/widget-a11y.js";

export async function initLeastSquaresRegularization(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `<div class="widget-loading-indicator">Loading regression tools...</div>`;
    const pyodide = await getPyodide(["scikit-learn"]);

    container.innerHTML = `
        <div class="widget-container">
            <div class="widget-canvas-container" style="width:100%;height:400px;cursor:crosshair;"></div>
            <div class="widget-controls" style="padding:15px;">
                <div class="control-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;">
                    <div>
                        <label class="widget-label" for="degree-slider">Polynomial degree: <span id="degree-val">3</span></label>
                        <input type="range" id="degree-slider" min="1" max="15" value="3" class="widget-slider">
                    </div>
                    <div>
                        <label class="widget-label" for="reg-type-select">Regularization</label>
                        <select id="reg-type-select" class="widget-select">
                            <option value="None">None (OLS)</option>
                            <option value="L2">Ridge (L2)</option>
                            <option value="L1">Lasso (L1)</option>
                        </select>
                    </div>
                    <div id="lambda-control" hidden>
                        <label class="widget-label" for="lambda-slider">Penalty lambda: <span id="lambda-val">0.10</span></label>
                        <input type="range" id="lambda-slider" min="0" max="2" step="0.02" value="0.10" class="widget-slider">
                    </div>
                </div>
                <div style="display:flex;gap:8px;margin-top:16px;flex-wrap:wrap;">
                    <button id="clear-points-btn" class="widget-btn">Clear</button>
                    <button id="add-noise-btn" class="widget-btn primary">Load seeded sine data</button>
                </div>
                <p class="widget-note">Solid points are training observations. Hollow points are held out and never used to fit the curve. Compare training and validation error as degree changes.</p>
                <div class="widget-output" id="error-display" aria-live="polite"></div>
            </div>
        </div>`;

    const errorDisplay = container.querySelector("#error-display");
    const degreeSlider = container.querySelector("#degree-slider");
    const degreeVal = container.querySelector("#degree-val");
    const regTypeSelect = container.querySelector("#reg-type-select");
    const lambdaControl = container.querySelector("#lambda-control");
    const lambdaSlider = container.querySelector("#lambda-slider");
    const lambdaVal = container.querySelector("#lambda-val");
    const clearBtn = container.querySelector("#clear-points-btn");
    const addNoiseBtn = container.querySelector("#add-noise-btn");
    const plotContainer = container.querySelector(".widget-canvas-container");

    let training = [];
    let validation = [];
    let showTruth = false;
    let svg, x, y, overlay;

    const pythonCode = `
from sklearn.linear_model import LinearRegression, Lasso, Ridge
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_squared_error
import numpy as np

def fit_model(train_data, validation_data, degree, reg_type, lambda_val):
    if len(train_data) < 2:
        return {"line": None, "train_error": None, "validation_error": None,
                "coef_norm": None, "nonzero": None, "error": "Need at least two training points."}

    X_train = np.asarray([p['x'] for p in train_data], dtype=float).reshape(-1, 1)
    y_train = np.asarray([p['y'] for p in train_data], dtype=float)
    lam = max(float(lambda_val), 0.0)
    n = X_train.shape[0]

    if reg_type == "L1":
        estimator = Lasso(alpha=max(lam, 1e-8), max_iter=100000, tol=1e-7, fit_intercept=True)
    elif reg_type == "L2":
        # Ridge solves SSE + alpha ||b||^2. alpha=n*lambda matches
        # (1/(2n))SSE + (lambda/2)||b||^2.
        estimator = Ridge(alpha=n * lam, fit_intercept=True)
    else:
        estimator = LinearRegression(fit_intercept=True)

    model = make_pipeline(
        PolynomialFeatures(int(degree), include_bias=False),
        StandardScaler(),
        estimator,
    )
    try:
        model.fit(X_train, y_train)
        line_x = np.linspace(-5.0, 5.0, 240).reshape(-1, 1)
        line_y = model.predict(line_x)
        train_error = float(mean_squared_error(y_train, model.predict(X_train)))
        val_error = None
        if validation_data:
            X_val = np.asarray([p['x'] for p in validation_data], dtype=float).reshape(-1, 1)
            y_val = np.asarray([p['y'] for p in validation_data], dtype=float)
            val_error = float(mean_squared_error(y_val, model.predict(X_val)))
        coef = np.asarray(estimator.coef_, dtype=float).ravel()
        return {
            "line": np.column_stack((line_x.ravel(), line_y)).tolist(),
            "train_error": train_error,
            "validation_error": val_error,
            "coef_norm": float(np.linalg.norm(coef)),
            "nonzero": int(np.count_nonzero(np.abs(coef) > 1e-8)),
            "error": None,
        }
    except Exception as exc:
        return {"line": None, "train_error": None, "validation_error": None,
                "coef_norm": None, "nonzero": None, "error": str(exc)}
`;
    await pyodide.runPythonAsync(pythonCode);
    const fitModel = pyodide.globals.get("fit_model");

    function seededNormalFactory(seed = 20260821) {
        let state = seed >>> 0;
        const uniform = () => {
            state = (1664525 * state + 1013904223) >>> 0;
            return (state + 0.5) / 4294967296;
        };
        let spare = null;
        return () => {
            if (spare !== null) { const z = spare; spare = null; return z; }
            const u1 = Math.max(uniform(), 1e-12);
            const u2 = uniform();
            const r = Math.sqrt(-2 * Math.log(u1));
            const theta = 2 * Math.PI * u2;
            spare = r * Math.sin(theta);
            return r * Math.cos(theta);
        };
    }

    function setupChart() {
        plotContainer.innerHTML = "";
        const margin = {top:20,right:20,bottom:42,left:52};
        const outerW = Math.max(360, plotContainer.clientWidth || 640);
        const outerH = Math.max(280, plotContainer.clientHeight || 400);
        const width = outerW - margin.left - margin.right;
        const height = outerH - margin.top - margin.bottom;
        svg = d3.select(plotContainer).append("svg")
            .attr("width", "100%").attr("height", "100%").attr("viewBox", `0 0 ${outerW} ${outerH}`)
            .attr("role", "img").attr("aria-label", "Polynomial regression with training and held-out validation points")
            .append("g").attr("transform", `translate(${margin.left},${margin.top})`);
        x = d3.scaleLinear().domain([-5,5]).range([0,width]);
        y = d3.scaleLinear().domain([-5,5]).range([height,0]);
        svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
        svg.append("g").call(d3.axisLeft(y));
        svg.append("path").attr("class", "ground-truth").attr("fill","none")
            .attr("stroke","var(--text-tertiary)").attr("stroke-width",1.5).attr("stroke-dasharray","4,4");
        svg.append("path").attr("class", "regression-line").attr("fill","none")
            .attr("stroke","var(--color-accent)").attr("stroke-width",3);
        svg.append("g").attr("class", "train-points");
        svg.append("g").attr("class", "validation-points");
        overlay = svg.append("rect").attr("width",width).attr("height",height)
            .style("fill","transparent").style("pointer-events","all").style("cursor","crosshair")
            .on("click", (event) => {
                const [mx,my] = d3.pointer(event, svg.node());
                training.push({x:x.invert(mx), y:y.invert(my)});
                showTruth = false;
                drawPoints();
                updateRegression();
            });
        installWidgetAccessibility(container, {keyboardPointerTarget: overlay.node()});
        drawPoints();
        updateRegression();
    }

    function drawPoints() {
        if (!svg) return;
        svg.select(".train-points").selectAll("circle").data(training).join("circle")
            .attr("cx",d=>x(d.x)).attr("cy",d=>y(d.y)).attr("r",5)
            .attr("fill","var(--color-primary)").attr("stroke","var(--bg-surface-1)").attr("stroke-width",1);
        svg.select(".validation-points").selectAll("circle").data(validation).join("circle")
            .attr("cx",d=>x(d.x)).attr("cy",d=>y(d.y)).attr("r",5)
            .attr("fill","var(--bg-surface-1)").attr("stroke","var(--color-warning)").attr("stroke-width",2);
        const truth = showTruth ? d3.range(-5,5.001,0.05).map(xx=>[xx, 2.4*Math.sin(xx/1.8)]) : [];
        svg.select(".ground-truth").datum(truth).attr("d", truth.length ? d3.line().x(d=>x(d[0])).y(d=>y(d[1])) : null);
    }

    async function updateRegression() {
        if (!svg) return;
        const degree = +degreeSlider.value;
        const regType = regTypeSelect.value;
        const lambda = +lambdaSlider.value;
        degreeVal.textContent = degree;
        lambdaVal.textContent = lambda.toFixed(2);
        lambdaControl.hidden = regType === "None";
        if (training.length < 2) {
            svg.select(".regression-line").attr("d", null);
            errorDisplay.textContent = "Add at least two training points.";
            return;
        }
        const raw = await fitModel(training, validation, degree, regType, lambda);
        const result = raw.toJs({create_proxies:false});
        if (result?.error) {
            svg.select(".regression-line").attr("d", null);
            errorDisplay.textContent = `Fit failed: ${result.error}`;
            return;
        }
        svg.select(".regression-line").datum(result.line)
            .transition().duration(motionDuration(180))
            .attr("d", d3.line().x(d=>x(d[0])).y(d=>y(d[1])));
        const val = result.validation_error == null ? "not available" : result.validation_error.toFixed(4);
        const penalty = regType === "None" ? "OLS" : `${regType} with λ=${lambda.toFixed(2)}`;
        errorDisplay.innerHTML = `<strong>${penalty}</strong><br>Training MSE: ${result.train_error.toFixed(4)} · Validation MSE: ${val}<br>Coefficient L2 norm: ${result.coef_norm.toFixed(3)} · Active polynomial terms: ${result.nonzero}`;
    }

    function loadSeededData() {
        const normal = seededNormalFactory();
        training = [];
        validation = [];
        for (let i=0;i<60;i++) {
            const xx = -4.8 + 9.6 * i / 59;
            const point = {x:xx, y:2.4*Math.sin(xx/1.8) + 0.55*normal()};
            if (i % 4 === 0) validation.push(point); else training.push(point);
        }
        showTruth = true;
        drawPoints();
        updateRegression();
    }

    degreeSlider.addEventListener("input", updateRegression);
    regTypeSelect.addEventListener("change", updateRegression);
    lambdaSlider.addEventListener("input", updateRegression);
    clearBtn.addEventListener("click", () => { training=[]; validation=[]; showTruth=false; drawPoints(); updateRegression(); });
    addNoiseBtn.addEventListener("click", loadSeededData);

    createManagedResizeObserver(() => setupChart()).observe(plotContainer);
    setupChart();
    loadSeededData();
}
