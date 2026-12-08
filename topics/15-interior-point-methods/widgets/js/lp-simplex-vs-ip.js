/**
 * Widget: LP Path Comparison: edge-walk simplex geometry vs barrier central path.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initSimplexVsIPM(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="svi-widget">
            <div class="widget-controls">
                <p>Drag the objective vector. The blue path moves between adjacent LP vertices; the accent path follows log-barrier minimizers.</p>
                <div class="legend">
                    <span style="color:var(--color-primary);">―</span> Vertex edge walk
                    <span style="color:var(--color-accent);margin-left:10px;">―</span> Barrier central path
                </div>
            </div>
            <div class="widget-canvas-container"></div>
            <div id="svi-output" class="widget-output" aria-live="polite"></div>
        </div>`;

    const plotContainer = container.querySelector(".widget-canvas-container");
    const output = container.querySelector("#svi-output");
    let c = [-1, -1];
    const bUb = [8, 7];
    const aUb = [[1, 2], [2, 1]];

    const margin = { top: 20, right: 20, bottom: 40, left: 40 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 340;
    const svg = d3.select(plotContainer).append("svg")
        .attr("width", "100%").attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .append("g").attr("transform", `translate(${margin.left},${margin.top})`);
    const x = d3.scaleLinear().domain([0, 5]).range([0, width]);
    const y = d3.scaleLinear().domain([0, 5]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));
    const visGroup = svg.append("g");

    const pyodide = await getPyodide(["numpy"]);
    const pythonCode = `
import itertools
import json
import numpy as np

def _barrier_value(x, t, c, A, b):
    slack = b - A @ x
    if np.any(x <= 0) or np.any(slack <= 0):
        return np.inf
    return float(t * (c @ x) - np.log(slack).sum() - np.log(x).sum())

def _centering_step(x, t, c, A, b):
    for _ in range(40):
        slack = b - A @ x
        if np.any(x <= 0) or np.any(slack <= 0):
            return None
        grad = t * c + A.T @ (1.0 / slack) - 1.0 / x
        H = A.T @ np.diag(1.0 / (slack ** 2)) @ A + np.diag(1.0 / (x ** 2))
        try:
            dx = np.linalg.solve(H, -grad)
        except np.linalg.LinAlgError:
            return None
        decrement_sq = float(-grad @ dx)
        if decrement_sq / 2.0 <= 1e-10:
            break
        alpha = 1.0
        while alpha > 1e-12:
            candidate = x + alpha * dx
            if np.all(candidate > 0) and np.all(b - A @ candidate > 0):
                if _barrier_value(candidate, t, c, A, b) <= _barrier_value(x, t, c, A, b) + 0.01 * alpha * float(grad @ dx):
                    x = candidate
                    break
            alpha *= 0.5
        if alpha <= 1e-12:
            break
    return x

def get_paths(c_list, A_list, b_list):
    c = np.asarray(c_list, dtype=float)
    A = np.asarray(A_list, dtype=float)
    b = np.asarray(b_list, dtype=float)

    # Enumerate all 2-D vertices from active pairs, including x >= 0.
    G = np.vstack([A, -np.eye(2)])
    h = np.concatenate([b, np.zeros(2)])
    vertices = []
    for i, j in itertools.combinations(range(G.shape[0]), 2):
        M = G[[i, j]]
        rhs = h[[i, j]]
        try:
            point = np.linalg.solve(M, rhs)
        except np.linalg.LinAlgError:
            continue
        if np.all(G @ point <= h + 1e-9):
            if not any(np.linalg.norm(point - old) <= 1e-8 for old in vertices):
                vertices.append(point)
    if len(vertices) < 3:
        return json.dumps({"vertices": [], "simplex": [], "ip": []})

    centroid = np.mean(vertices, axis=0)
    vertices.sort(key=lambda point: np.arctan2(point[1] - centroid[1], point[0] - centroid[0]))

    # A 2-D simplex-style path: start at the origin vertex and only move to an
    # adjacent polygon vertex when it strictly improves the linear objective.
    current = min(range(len(vertices)), key=lambda k: np.linalg.norm(vertices[k]))
    simplex = [vertices[current].copy()]
    visited = {current}
    for _ in range(len(vertices)):
        candidates = [(current - 1) % len(vertices), (current + 1) % len(vertices)]
        improving = [k for k in candidates if float(c @ vertices[k]) < float(c @ vertices[current]) - 1e-10]
        if not improving:
            break
        nxt = min(improving, key=lambda k: float(c @ vertices[k]))
        if nxt in visited:
            break
        current = nxt
        visited.add(current)
        simplex.append(vertices[current].copy())

    # Warm-started barrier minimizers approximate the central path.
    x = np.mean(vertices, axis=0)
    x = np.maximum(x, 1e-3)
    ip_path = []
    for t in np.logspace(-1, 2.7, 24):
        centered = _centering_step(x.copy(), float(t), c, A, b)
        if centered is None:
            break
        x = centered
        ip_path.append(x.tolist())

    return json.dumps({
        "vertices": [point.tolist() for point in vertices],
        "simplex": [point.tolist() for point in simplex],
        "ip": ip_path,
    })
`;
    await pyodide.runPythonAsync(pythonCode);
    const getPaths = pyodide.globals.get("get_paths");

    async function update() {
        visGroup.selectAll("*").remove();
        const result = JSON.parse(await getPaths(c, aUb, bUb));
        if (!result.vertices.length) {
            output.textContent = "No bounded feasible polygon was found.";
            return;
        }

        const contours = d3.range(-10, 11, 1).map((value) => {
            if (Math.abs(c[1]) > 1e-8) return [[0, value / c[1]], [5, (value - 5 * c[0]) / c[1]]];
            const xValue = value / (Math.abs(c[0]) > 1e-8 ? c[0] : 1);
            return [[xValue, 0], [xValue, 5]];
        });
        visGroup.append("g").selectAll("path").data(contours).join("path")
            .attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])))
            .attr("fill", "none").attr("stroke", "var(--color-surface-1)").attr("stroke-dasharray", "2,2");

        visGroup.append("path").datum(result.vertices)
            .attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])) + "Z")
            .attr("fill", "var(--color-primary-light)").attr("opacity", 0.45)
            .attr("stroke", "var(--color-primary)");
        visGroup.append("path").datum(result.simplex)
            .attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])))
            .attr("fill", "none").attr("stroke", "var(--color-primary)").attr("stroke-width", 3);
        visGroup.append("path").datum(result.ip)
            .attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])))
            .attr("fill", "none").attr("stroke", "var(--color-accent)").attr("stroke-width", 3);

        const handle = [-c[0] * 0.5, -c[1] * 0.5];
        visGroup.append("line").attr("x1", x(0)).attr("y1", y(0)).attr("x2", x(handle[0])).attr("y2", y(handle[1]))
            .attr("stroke", "var(--color-danger)").attr("stroke-width", 2).attr("marker-end", "url(#arrow-svi)");
        visGroup.append("circle").attr("cx", x(handle[0])).attr("cy", y(handle[1])).attr("r", 8)
            .attr("fill", "transparent").attr("stroke", "var(--color-danger)").style("cursor", "move")
            .call(d3.drag().on("drag", (event) => {
                c = [-2 * x.invert(event.x), -2 * y.invert(event.y)];
                update();
            }))
            .call(keyboardNudge("LP objective vector", (dx, dy) => { c = [c[0] - 2*dx, c[1] - 2*dy]; update(); }, { step: 0.05 }));
        output.textContent = `Objective c=(${c[0].toFixed(2)}, ${c[1].toFixed(2)}). Vertex path: ${result.simplex.length} points; central path: ${result.ip.length} barrier solves.`;
    }

    svg.append("defs").append("marker").attr("id", "arrow-svi").attr("viewBox", "0 -5 10 10")
        .attr("refX", 10).attr("refY", 0).attr("markerWidth", 6).attr("markerHeight", 6).attr("orient", "auto")
        .append("path").attr("d", "M0,-5L10,0L0,5").attr("fill", "var(--color-danger)");
    installWidgetAccessibility(container);
    update();
}
