/**
 * Widget: Best-Fit Shape Finder
 *
 * Line: total least squares via the SVD of centered points.
 * Circle: geometric least squares, initialized by an algebraic circle fit and
 * refined by Gauss-Newton on radial residuals.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";
import { installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initBestFitShapeFinder(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="best-fit-shape-widget">
            <fieldset class="widget-controls">
                <legend>Fit type</legend>
                <input type="radio" id="fit-line" name="shape-type-${containerId}" value="line" checked>
                <label for="fit-line">Orthogonal-regression line</label>
                <input type="radio" id="fit-circle" name="shape-type-${containerId}" value="circle">
                <label for="fit-circle">Geometric least-squares circle</label>
                <button id="bf-clear-btn" type="button">Clear points</button>
            </fieldset>
            <div class="keyboard-plot widget-canvas-container" aria-label="Point plane. Use arrow keys to move the keyboard cursor and Enter to add a point."></div>
            <p class="widget-instructions" id="bf-instructions-${containerId}">Click the plot, or use its keyboard cursor, to add points. The fit updates after each point.</p>
            <div id="result-display" class="widget-output" aria-live="polite"></div>
        </div>`;

    const plotContainer = container.querySelector(".widget-canvas-container");
    const clearBtn = container.querySelector("#bf-clear-btn");
    const resultDisplay = container.querySelector("#result-display");
    let points = [];
    let fitType = "line";

    const margin = {top: 20, right: 20, bottom: 40, left: 44};
    const width = Math.max(320, (plotContainer.clientWidth || 584) - margin.left - margin.right);
    const height = 340;
    const rootSvg = d3.select(plotContainer).append("svg")
        .attr("width", "100%").attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .attr("role", "img")
        .attr("aria-label", "Interactive point plane for total least-squares line and geometric circle fitting");
    const svg = rootSvg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);

    const x = d3.scaleLinear().domain([-5, 5]).range([0, width]);
    const y = d3.scaleLinear().domain([-5, 5]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));

    const pointsGroup = svg.append("g");
    const bestFitLine = svg.append("line").attr("stroke", "var(--color-accent)").attr("stroke-width", 2.5);
    const bestFitCircle = svg.append("circle").attr("stroke", "var(--color-accent)").attr("stroke-width", 2.5).attr("fill", "none");
    const hit = svg.append("rect").attr("width", width).attr("height", height).style("fill", "transparent").style("pointer-events", "all");

    function addPointFromEvent(event) {
        const [mx, my] = d3.pointer(event, svg.node());
        points.push([x.invert(mx), y.invert(my)]);
        drawPoints();
        updateBestFitShape();
    }
    hit.on("click", addPointFromEvent);

    container.querySelectorAll(`input[name="shape-type-${containerId}"]`).forEach(radio => {
        radio.addEventListener("change", event => {
            fitType = event.target.value;
            updateBestFitShape();
        });
    });

    const pyodide = await getPyodide(["numpy"]);
    await pyodide.runPythonAsync(`
import json
import numpy as np

def find_best_fit_line(points_list):
    if len(points_list) < 2:
        return None
    P = np.asarray(points_list, dtype=float)
    center = P.mean(axis=0)
    _, singular, Vt = np.linalg.svd(P - center, full_matrices=False)
    direction = Vt[0]
    normal = np.array([-direction[1], direction[0]])
    signed = (P - center) @ normal
    p1 = center - 10.0 * direction
    p2 = center + 10.0 * direction
    return json.dumps({
        "p1": p1.tolist(), "p2": p2.tolist(),
        "center": center.tolist(), "normal": normal.tolist(),
        "rms": float(np.sqrt(np.mean(signed**2))),
        "singular_values": singular.tolist(),
    })

def find_best_fit_circle(points_list):
    if len(points_list) < 3:
        return None
    P = np.asarray(points_list, dtype=float)
    x = P[:, 0]
    y = P[:, 1]
    # Algebraic initialization: x^2+y^2 = 2*cx*x + 2*cy*y + d.
    A = np.column_stack((2.0*x, 2.0*y, np.ones_like(x)))
    rhs = x*x + y*y
    beta, _, rank, _ = np.linalg.lstsq(A, rhs, rcond=None)
    if rank < 3:
        return None
    cx, cy, d = beta
    r2 = d + cx*cx + cy*cy
    if not np.isfinite(r2) or r2 <= 0:
        return None
    radius = float(np.sqrt(r2))

    # Gauss-Newton refinement of sum_i (||p_i-c|| - r)^2.
    params = np.array([cx, cy, radius], dtype=float)
    for _ in range(30):
        dx = x - params[0]
        dy = y - params[1]
        dist = np.sqrt(dx*dx + dy*dy)
        safe = np.maximum(dist, 1e-12)
        residual = dist - params[2]
        J = np.column_stack((-dx/safe, -dy/safe, -np.ones_like(dist)))
        step, _, rank_j, _ = np.linalg.lstsq(J, -residual, rcond=None)
        if rank_j < 3 or not np.all(np.isfinite(step)):
            break
        trial = params + step
        if trial[2] <= 1e-10:
            trial[2] = max(params[2] * 0.5, 1e-10)
        params = trial
        if np.linalg.norm(step) <= 1e-10 * (1.0 + np.linalg.norm(params)):
            break

    dx = x - params[0]
    dy = y - params[1]
    residual = np.sqrt(dx*dx + dy*dy) - params[2]
    return json.dumps({
        "cx": float(params[0]), "cy": float(params[1]), "r": float(params[2]),
        "rms": float(np.sqrt(np.mean(residual**2))),
    })
`);
    const fitLine = pyodide.globals.get("find_best_fit_line");
    const fitCircle = pyodide.globals.get("find_best_fit_circle");

    function drawPoints() {
        pointsGroup.selectAll("circle").data(points).join("circle")
            .attr("cx", d => x(d[0])).attr("cy", d => y(d[1])).attr("r", 4)
            .attr("fill", "var(--color-primary)");
    }

    async function updateBestFitShape() {
        bestFitLine.style("display", "none");
        bestFitCircle.style("display", "none");
        resultDisplay.textContent = "";
        if (fitType === "line" && points.length >= 2) {
            const raw = await fitLine(points);
            if (!raw) return;
            const line = JSON.parse(raw);
            bestFitLine.attr("x1", x(line.p1[0])).attr("y1", y(line.p1[1]))
                .attr("x2", x(line.p2[0])).attr("y2", y(line.p2[1])).style("display", "block");
            resultDisplay.textContent = `Orthogonal-regression RMS distance: ${line.rms.toFixed(3)}`;
        } else if (fitType === "circle" && points.length >= 3) {
            const raw = await fitCircle(points);
            if (!raw) {
                resultDisplay.textContent = "The current points do not determine a stable circle fit (for example, they may be nearly collinear).";
                return;
            }
            const circle = JSON.parse(raw);
            bestFitCircle.attr("cx", x(circle.cx)).attr("cy", y(circle.cy))
                .attr("r", circle.r * width / 10).style("display", "block");
            resultDisplay.textContent = `Center (${circle.cx.toFixed(2)}, ${circle.cy.toFixed(2)}), radius ${circle.r.toFixed(2)}, radial RMS ${circle.rms.toFixed(3)}`;
        }
    }

    clearBtn.addEventListener("click", () => { points = []; drawPoints(); updateBestFitShape(); });
    installWidgetAccessibility(container, { keyboardPointerTarget: hit.node(), descriptionId: `bf-instructions-${containerId}` });
    updateBestFitShape();
}
