/**
 * Widget: SVM Margin Explorer
 *
 * The hard-margin SVM in two dimensions can be read geometrically: when the
 * class convex hulls are disjoint, the maximum-margin boundary is the
 * perpendicular bisector of their shortest connecting segment. This widget
 * computes that segment exactly for the small point sets drawn on screen.
 */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { keyboardNudge, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export function initSVMMargin(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="svm-margin-widget">
            <div class="widget-canvas-container"></div>
            <div class="widget-controls" style="padding: 15px;">
                <label for="svm-class-select">Add points for:</label>
                <select id="svm-class-select">
                    <option value="-1">Class -1</option>
                    <option value="1">Class +1</option>
                </select>
                <button id="svm-clear-btn">Clear points</button>
            </div>
            <p class="widget-instructions">Click to add points. Drag outlined support vectors. The boundary is recomputed from the shortest segment between the two class convex hulls.</p>
            <div class="widget-output" id="margin-output" aria-live="polite"></div>
        </div>
    `;

    const classSelect = container.querySelector("#svm-class-select");
    const clearBtn = container.querySelector("#svm-clear-btn");
    const plotContainer = container.querySelector(".widget-canvas-container");
    const outputDiv = container.querySelector("#margin-output");

    const margin = { top: 20, right: 20, bottom: 40, left: 40 };
    const width = Math.max(320, (plotContainer.clientWidth || 600) - margin.left - margin.right);
    const height = 400 - margin.top - margin.bottom;
    const svg = d3.select(plotContainer).append("svg")
        .attr("width", "100%")
        .attr("height", height + margin.top + margin.bottom)
        .attr("viewBox", `0 0 ${width + margin.left + margin.right} ${height + margin.top + margin.bottom}`)
        .append("g")
        .attr("transform", `translate(${margin.left},${margin.top})`);

    const x = d3.scaleLinear().domain([-5, 5]).range([0, width]);
    const y = d3.scaleLinear().domain([-5, 5]).range([height, 0]);
    svg.append("g").attr("transform", `translate(0,${height})`).call(d3.axisBottom(x));
    svg.append("g").call(d3.axisLeft(y));

    let points = [
        { x: -3, y: -2, class: -1 }, { x: -2, y: 1, class: -1 },
        { x: 3, y: 2, class: 1 }, { x: 2, y: -1, class: 1 },
    ];

    svg.append("rect")
        .attr("width", width).attr("height", height)
        .style("fill", "transparent").style("pointer-events", "all")
        .on("click", event => {
            const [mx, my] = d3.pointer(event, svg.node());
            points.push({ x: x.invert(mx), y: y.invert(my), class: Number(classSelect.value) });
            update();
        });

    const hullMinus = svg.append("path").attr("fill", "var(--color-primary)").attr("fill-opacity", 0.08).attr("stroke", "var(--color-primary)").attr("stroke-opacity", 0.35);
    const hullPlus = svg.append("path").attr("fill", "var(--color-accent)").attr("fill-opacity", 0.08).attr("stroke", "var(--color-accent)").attr("stroke-opacity", 0.35);
    const boundary = svg.append("line").attr("stroke", "var(--color-text-main)").attr("stroke-width", 2.5);
    const marginP = svg.append("line").attr("stroke", "var(--color-accent)").attr("stroke-width", 1.5).attr("stroke-dasharray", "4 4");
    const marginN = svg.append("line").attr("stroke", "var(--color-primary)").attr("stroke-width", 1.5).attr("stroke-dasharray", "4 4");
    const closestSegment = svg.append("line").attr("stroke", "var(--color-text-muted)").attr("stroke-dasharray", "3 3");

    const drag = d3.drag().on("drag", function(event, d) {
        if (!d.isSupport) return;
        const [mx, my] = d3.pointer(event, svg.node());
        d.x = Math.max(-5, Math.min(5, x.invert(mx)));
        d.y = Math.max(-5, Math.min(5, y.invert(my)));
        update();
    });

    function convexHull(classPoints) {
        const raw = classPoints.map(p => [p.x, p.y]);
        if (raw.length <= 2) return raw;
        return d3.polygonHull(raw) || raw;
    }

    function edges(poly) {
        if (poly.length < 2) return [];
        if (poly.length === 2) return [[poly[0], poly[1]]];
        return poly.map((p, i) => [p, poly[(i + 1) % poly.length]]);
    }

    function closestPointOnSegment(p, a, b) {
        const dx = b[0] - a[0], dy = b[1] - a[1];
        const denom = dx * dx + dy * dy;
        if (denom <= 1e-15) return [...a];
        const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / denom));
        return [a[0] + t * dx, a[1] + t * dy];
    }

    function orientation(a, b, c) {
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    }

    function onSegment(a, b, p) {
        return Math.abs(orientation(a, b, p)) <= 1e-9 &&
            p[0] >= Math.min(a[0], b[0]) - 1e-9 && p[0] <= Math.max(a[0], b[0]) + 1e-9 &&
            p[1] >= Math.min(a[1], b[1]) - 1e-9 && p[1] <= Math.max(a[1], b[1]) + 1e-9;
    }

    function segmentsIntersect(a, b, c, d) {
        const o1 = orientation(a, b, c), o2 = orientation(a, b, d);
        const o3 = orientation(c, d, a), o4 = orientation(c, d, b);
        if ((o1 > 1e-9 && o2 < -1e-9 || o1 < -1e-9 && o2 > 1e-9) &&
            (o3 > 1e-9 && o4 < -1e-9 || o3 < -1e-9 && o4 > 1e-9)) return true;
        return onSegment(a, b, c) || onSegment(a, b, d) || onSegment(c, d, a) || onSegment(c, d, b);
    }

    function hullsIntersect(a, b) {
        if (a.length >= 3 && b.length && d3.polygonContains(a, b[0])) return true;
        if (b.length >= 3 && a.length && d3.polygonContains(b, a[0])) return true;
        return edges(a).some(([a0, a1]) => edges(b).some(([b0, b1]) => segmentsIntersect(a0, a1, b0, b1)));
    }

    function closestHullPair(a, b) {
        if (!a.length || !b.length) return null;
        if (hullsIntersect(a, b)) return { distance: 0, a: null, b: null };
        let best = { distance2: Infinity, a: a[0], b: b[0] };
        const consider = (pa, pb) => {
            const d2 = (pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2;
            if (d2 < best.distance2) best = { distance2: d2, a: [...pa], b: [...pb] };
        };
        if (b.length === 1) for (const pa of a) consider(pa, b[0]);
        else for (const pa of a) for (const [b0, b1] of edges(b)) consider(pa, closestPointOnSegment(pa, b0, b1));
        if (a.length === 1) for (const pb of b) consider(a[0], pb);
        else for (const pb of b) for (const [a0, a1] of edges(a)) consider(closestPointOnSegment(pb, a0, a1), pb);
        return { distance: Math.sqrt(best.distance2), a: best.a, b: best.b };
    }

    function drawHull(path, poly) {
        if (poly.length >= 3) path.attr("d", d3.line().curve(d3.curveLinearClosed).x(d => x(d[0])).y(d => y(d[1]))(poly));
        else if (poly.length === 2) path.attr("d", d3.line().x(d => x(d[0])).y(d => y(d[1]))(poly));
        else path.attr("d", null);
    }

    function drawHyperplane(line, w, b, level) {
        let p1, p2;
        if (Math.abs(w[1]) > 1e-10) {
            p1 = [-5, (level - b - w[0] * -5) / w[1]];
            p2 = [5, (level - b - w[0] * 5) / w[1]];
        } else {
            const xx = (level - b) / w[0];
            p1 = [xx, -5]; p2 = [xx, 5];
        }
        line.attr("x1", x(p1[0])).attr("y1", y(p1[1])).attr("x2", x(p2[0])).attr("y2", y(p2[1])).style("opacity", 1);
    }

    function update() {
        const minusPoints = points.filter(p => p.class === -1);
        const plusPoints = points.filter(p => p.class === 1);
        const minus = convexHull(minusPoints);
        const plus = convexHull(plusPoints);
        drawHull(hullMinus, minus);
        drawHull(hullPlus, plus);

        points.forEach(p => { p.isSupport = false; });
        boundary.style("opacity", 0); marginP.style("opacity", 0); marginN.style("opacity", 0); closestSegment.style("opacity", 0);

        let supportIndices = [];
        if (!minus.length || !plus.length) {
            outputDiv.textContent = "Add at least one point from each class.";
        } else {
            const pair = closestHullPair(minus, plus);
            if (!pair || pair.distance <= 1e-8) {
                outputDiv.textContent = "The class convex hulls intersect or touch, so a hard-margin separator does not exist.";
            } else {
                // Orient delta from class -1 hull to class +1 hull.
                const delta = [pair.b[0] - pair.a[0], pair.b[1] - pair.a[1]];
                const d2 = delta[0] ** 2 + delta[1] ** 2;
                const w = [2 * delta[0] / d2, 2 * delta[1] / d2];
                const mid = [(pair.a[0] + pair.b[0]) / 2, (pair.a[1] + pair.b[1]) / 2];
                const b0 = -(w[0] * mid[0] + w[1] * mid[1]);

                supportIndices = points.map((p, i) => ({ i, margin: p.class * (w[0] * p.x + w[1] * p.y + b0) }))
                    .filter(item => Math.abs(item.margin - 1) <= 2e-5)
                    .map(item => item.i);
                supportIndices.forEach(i => { points[i].isSupport = true; });

                drawHyperplane(boundary, w, b0, 0);
                drawHyperplane(marginP, w, b0, 1);
                drawHyperplane(marginN, w, b0, -1);
                closestSegment.attr("x1", x(pair.a[0])).attr("y1", y(pair.a[1])).attr("x2", x(pair.b[0])).attr("y2", y(pair.b[1])).style("opacity", 1);

                const geometricMargin = pair.distance / 2;
                outputDiv.innerHTML = `Geometric margin: <strong>${geometricMargin.toFixed(3)}</strong> · margin-strip width: ${pair.distance.toFixed(3)} · support vectors: ${supportIndices.length}`;
            }
        }

        svg.selectAll(".datapoint").data(points).join("circle")
            .attr("class", "datapoint")
            .attr("cx", d => x(d.x)).attr("cy", d => y(d.y)).attr("r", 5)
            .attr("fill", d => d.class === -1 ? "var(--color-primary)" : "var(--color-accent)")
            .style("cursor", d => d.isSupport ? "move" : "default")
            .call(drag)
            .call(keyboardNudge(d => `${d.class > 0 ? "positive" : "negative"} class point${d.isSupport ? ", support candidate" : ""}`, (dx, dy, d) => {
                if (!d.isSupport) return;
                d.x = Math.max(-5, Math.min(5, d.x + dx));
                d.y = Math.max(-5, Math.min(5, d.y + dy));
                update();
            }, { step: 0.1 }));

        svg.selectAll(".sv-highlight").data(points.filter(p => p.isSupport)).join("circle")
            .attr("class", "sv-highlight")
            .attr("cx", d => x(d.x)).attr("cy", d => y(d.y)).attr("r", 10)
            .attr("fill", "none")
            .attr("stroke", d => d.class === -1 ? "var(--color-primary)" : "var(--color-accent)")
            .attr("stroke-width", 2);
    }

    clearBtn.addEventListener("click", () => { points = []; update(); });
    installWidgetAccessibility(container);
    update();
}
