/**
 * Widget: Convex Geometry Lab
 *
 * Description: A unified workspace for exploring convex sets.
 *              - Draw custom sets (polygons).
 *              - Add standard sets (balls, squares).
 *              - Apply operations: Intersection, Hull, Sum.
 *              - Label each set convex (C) or non-convex (NC) with a sampled chord test.
 * Version: 1.1.0 (Styled)
 */
import { createManagedResizeObserver, installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";
import * as d3 from "../../../../static/lib/d3/d3.esm.js";

export function initConvexGeometryLab(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // --- LAYOUT STRUCTURE ---
    container.innerHTML = `
        <div class="widget-container">
            <div class="widget-controls" style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center; padding:var(--space-3); background:var(--bg-surface-2);">
                <div class="control-group" style="margin-bottom: 0; display:flex; gap:8px;">
                    <button id="mode-draw" class="btn btn-sm btn-primary"><i data-feather="pen-tool" style="width:14px;margin-right:4px;"></i> Draw</button>
                    <button id="mode-add-circle" class="btn btn-sm btn-secondary"><i data-feather="circle" style="width:14px;margin-right:4px;"></i> Circle</button>
                    <button id="mode-add-square" class="btn btn-sm btn-secondary"><i data-feather="square" style="width:14px;margin-right:4px;"></i> Square</button>
                </div>
                <div style="border-left: 1px solid var(--border-subtle); height: 24px; margin: 0 8px;"></div>
                <div class="control-group" style="margin-bottom: 0; display: flex; gap: 8px;">
                    <select id="op-select" style="padding:4px; border-radius:4px; border:1px solid var(--border-subtle); font-size:var(--text-xs); color:var(--text-primary); background:var(--bg-surface-1);">
                        <option value="hull">Convex Hull</option>
                        <option value="intersect">Intersection</option>
                        <option value="union">Hull(Union)</option>
                        <option value="minkowski">Minkowski Sum</option>
                    </select>
                    <button id="apply-op" class="btn btn-sm btn-secondary">Apply</button>
                </div>
                 <div style="border-left: 1px solid var(--border-subtle); height: 24px; margin: 0 8px;"></div>
                <button id="clear-all" class="btn btn-sm btn-ghost" style="color:var(--error);"><i data-feather="trash-2" style="width:14px;"></i> Clear</button>
            </div>

            <div class="widget-canvas-container" id="lab-canvas" style="height: 500px; cursor: crosshair; background: var(--bg-surface-1); position:relative;">
                <div id="instruction-overlay" style="position: absolute; top: 16px; left: 50%; transform: translateX(-50%); background: var(--bg-glass-strong); border:1px solid var(--border-subtle); color: var(--text-primary); padding: 6px 16px; border-radius: 20px; font-size: 0.75rem; pointer-events: none; z-index:10; box-shadow:var(--shadow-sm);">
                    Click to add points. Double-click to finish polygon.
                </div>
            </div>

            <div id="lab-status" class="widget-output" role="status" aria-live="polite" style="min-height: 40px; display: flex; align-items: center; justify-content: center; background:var(--bg-surface-2); border-top:1px solid var(--border-subtle); font-size:var(--text-sm);">
                <span style="color: var(--text-tertiary);">Workspace ready. Add sets to begin.</span>
            </div>
        </div>
    `;

    if (typeof feather !== 'undefined') feather.replace();

    const canvas = document.getElementById('lab-canvas');
    const instruction = document.getElementById('instruction-overlay');
    const status = document.getElementById('lab-status');

    let svg;
    let width, height;
    let sets = []; 
    let currentDrawing = [];
    let isDrawing = false;
    let selectedSetIds = new Set();
    let nextId = 1;

    function init() {
        canvas.innerHTML = '';
        canvas.appendChild(instruction);
        width = canvas.clientWidth;
        height = canvas.clientHeight;

        svg = d3.select(canvas).append("svg")
            .attr("width", "100%").attr("height", "100%")
            .attr("viewBox", `0 0 ${width} ${height}`);

        const defs = svg.append("defs");
        const pattern = defs.append("pattern")
            .attr("id", "grid-bg")
            .attr("width", 20).attr("height", 20)
            .attr("patternUnits", "userSpaceOnUse");
        pattern.append("circle").attr("cx", 1).attr("cy", 1).attr("r", 1).attr("fill", "var(--border-subtle)");
        svg.append("rect").attr("width", "100%").attr("height", "100%").attr("fill", "url(#grid-bg)");

        svg.append("g").attr("class", "layer-sets");
        svg.append("g").attr("class", "layer-drawing");

        svg.on("click", onCanvasClick);
        svg.on("dblclick", finishDrawing);
        svg.on("mousemove", onMouseMove);

        instruction.style.display = 'none';
    }

    function startDrawingMode() {
        isDrawing = true;
        currentDrawing = [];
        instruction.textContent = "Click to add points. Double-click to close polygon.";
        instruction.style.display = 'block';
        svg.style("cursor", "crosshair");
    }

    function onCanvasClick(event) {
        if (!isDrawing) {
            if (event.target.tagName === 'svg' || event.target.tagName === 'rect') {
                selectedSetIds.clear();
                renderSets();
            }
            return;
        }
        const [x, y] = d3.pointer(event);
        currentDrawing.push([x, y]);
        renderDrawing();
    }

    function onMouseMove(event) {
        if (!isDrawing || currentDrawing.length === 0) return;
        const [x, y] = d3.pointer(event);
        const g = svg.select(".layer-drawing");
        g.select(".preview-line").remove();
        const last = currentDrawing[currentDrawing.length-1];
        g.append("line").attr("class", "preview-line")
            .attr("x1", last[0]).attr("y1", last[1]).attr("x2", x).attr("y2", y)
            .attr("stroke", "var(--accent-400)").attr("stroke-width", 1).attr("stroke-dasharray", "4 2");
    }

    function renderDrawing() {
        const g = svg.select(".layer-drawing");
        g.selectAll(".draw-pt").remove();
        g.selectAll(".draw-line").remove();

        if (currentDrawing.length > 0) {
             g.selectAll(".draw-pt").data(currentDrawing).enter().append("circle")
                .attr("class", "draw-pt").attr("cx", d => d[0]).attr("cy", d => d[1])
                .attr("r", 3).attr("fill", "var(--accent-500)");

            if (currentDrawing.length > 1) {
                const line = d3.line();
                g.append("path").attr("class", "draw-line").attr("d", line(currentDrawing))
                    .attr("fill", "none").attr("stroke", "var(--accent-400)").attr("stroke-width", 2);
            }
        }
    }

    function finishDrawing() {
        if (!isDrawing || currentDrawing.length < 3) return;
        addSet({ type: 'poly', points: currentDrawing, color: getRandomColor() });
        isDrawing = false;
        currentDrawing = [];
        svg.select(".layer-drawing").selectAll("*").remove();
        instruction.style.display = 'none';
        svg.style("cursor", "default");
    }

    function addSet(setProps) {
        const set = { id: nextId++, ...setProps };
        // Classify once, at creation: circles are convex by construction,
        // polygons get the sampled segment test.
        set.convexity = set.type === 'circle'
            ? { convex: true, sampledChords: 0, failingChords: 0 }
            : convexityReport(set.points);
        sets.push(set);
        selectedSetIds.clear();
        selectedSetIds.add(set.id);
        renderSets();
        updateStatus();
    }

    function describeSet(set, isSelected) {
        const kind = set.type === 'circle' ? "disk" : "polygon";
        const shape = set.convexity ? (set.convexity.convex ? "convex" : "non-convex") : "unclassified";
        return `Set ${set.id}, ${kind}, ${shape}${isSelected ? ", selected" : ""}. Press Enter to select, Shift+Enter to add to the selection.`;
    }

    function toggleSelection(id, additive) {
        if (additive) {
            if (selectedSetIds.has(id)) selectedSetIds.delete(id);
            else selectedSetIds.add(id);
        } else {
            selectedSetIds.clear();
            selectedSetIds.add(id);
        }
        renderSets(id);
        updateStatus();
    }

    function renderSets(focusId = null) {
        const g = svg.select(".layer-sets");
        g.selectAll(".set-group").remove();

        sets.forEach(set => {
            const isSelected = selectedSetIds.has(set.id);

            const grp = g.append("g").attr("class", "set-group")
                .attr("data-set-id", set.id)
                .attr("tabindex", 0)
                .attr("role", "button")
                .attr("aria-pressed", isSelected ? "true" : "false")
                .attr("aria-label", describeSet(set, isSelected))
                .style("cursor", "pointer")
                .on("click", (e) => {
                    e.stopPropagation();
                    toggleSelection(set.id, e.shiftKey);
                })
                .on("keydown", (e) => {
                    if (e.key !== "Enter" && e.key !== " ") return;
                    e.preventDefault();
                    e.stopPropagation();
                    toggleSelection(set.id, e.shiftKey);
                });

            const stroke = isSelected ? "white" : set.color;
            const strokeWidth = isSelected ? 3 : 2;
            const dash = isSelected ? "4 2" : null;

            if (set.type === 'poly') {
                grp.append("path")
                    .attr("d", d3.line().curve(d3.curveLinearClosed)(set.points))
                    .attr("fill", set.color).attr("fill-opacity", 0.4)
                    .attr("stroke", stroke).attr("stroke-width", strokeWidth)
                    .attr("stroke-dasharray", dash);
            } else if (set.type === 'circle') {
                 grp.append("circle")
                    .attr("cx", set.cx).attr("cy", set.cy).attr("r", set.r)
                    .attr("fill", set.color).attr("fill-opacity", 0.4)
                    .attr("stroke", stroke).attr("stroke-width", strokeWidth)
                    .attr("stroke-dasharray", dash);
            }

            // Visible convexity badge: C when every sampled chord stays inside,
            // NC when some sampled chord leaves the drawn set.
            if (set.convexity) {
                const anchor = set.type === 'circle'
                    ? [set.cx, set.cy]
                    : (set.points && set.points.length > 2 ? d3.polygonCentroid(set.points) : null);
                if (anchor && Number.isFinite(anchor[0]) && Number.isFinite(anchor[1])) {
                    grp.append("text")
                        .attr("class", "convexity-badge")
                        .attr("x", anchor[0]).attr("y", anchor[1])
                        .attr("text-anchor", "middle")
                        .attr("dominant-baseline", "middle")
                        .attr("font-size", 14)
                        .attr("font-weight", 700)
                        .attr("fill", set.convexity.convex ? "var(--success)" : "var(--error)")
                        .attr("style", "pointer-events:none; paint-order: stroke; stroke: rgba(0,0,0,0.6); stroke-width: 3px;")
                        .text(set.convexity.convex ? "C" : "NC");
                }
            }
        });

        if (focusId !== null) {
            const node = g.select(`[data-set-id="${focusId}"]`).node();
            if (node && typeof node.focus === "function") node.focus();
        }
    }

    function updateStatus() {
        const sel = Array.from(selectedSetIds).map(id => sets.find(s => s.id === id)).filter(Boolean);
        const labels = sets.map(s => `#${s.id} ${s.convexity && s.convexity.convex ? "C" : "NC"}`).join(", ");
        const tail = labels ? ` Convexity labels: ${labels}.` : "";
        if (sel.length === 0) status.innerHTML = `<span style="color:var(--text-tertiary);">Select sets to apply operations. Shift+Click or Shift+Enter for multi-select.${tail}</span>`;
        else status.innerHTML = `<span style="color:var(--text-primary);">${sel.length} sets selected.${tail}</span>`;
    }

    function applyOperation() {
        const op = document.getElementById('op-select').value;
        const sel = Array.from(selectedSetIds).map(id => sets.find(s => s.id === id)).filter(Boolean);
        if (sel.length === 0) {
            status.innerHTML = `<strong style="color:var(--warning)">Select at least one set first (Tab to a set, then press Enter).</strong>`;
            return;
        }
        if ((op === 'intersect' || op === 'minkowski') && sel.length < 2) {
            status.innerHTML = `<strong style="color:var(--warning)">This operation needs two selected sets; Shift+Click or Shift+Enter adds a second one.</strong>`;
            return;
        }

        // The algebra below is convex-set algebra. A hand-drawn non-convex
        // polygon can only enter it as its convex hull, so the substitution is
        // counted and disclosed in the status line instead of happening silently.
        let substitutedSets = 0;
        const polys = sel.map(s => {
            const points = s.type === 'circle' ? circleToPolygon(s) : s.points;
            if (s.type !== 'circle' && s.convexity && !s.convexity.convex) substitutedSets += 1;
            return d3.polygonHull(points) || points;
        });
        const substitutionNote = substitutedSets
            ? ` Computed on the convex hull of ${substitutedSets} drawn set${substitutedSets > 1 ? "s" : ""}, because ${substitutedSets > 1 ? "those sets are" : "that set is"} not convex.`
            : "";

        let resultPoly = [];
        let msg = "";

        if (op === 'hull') {
            const allPoints = polys.flat();
            resultPoly = d3.polygonHull(allPoints);
            msg = "Convex Hull";
        } else if (op === 'intersect') {
            resultPoly = polys.slice(1).reduce((acc, clip) => intersectConvexPolygons(acc, clip), polys[0]);
            msg = "Intersection";
        } else if (op === 'union') {
             const allPoints = polys.flat();
            resultPoly = d3.polygonHull(allPoints);
            msg = "Hull of Union";
        } else if (op === 'minkowski') {
            resultPoly = minkowskiSum(polys[0], polys[1]);
            msg = "Minkowski Sum";
        }

        if (resultPoly && resultPoly.length > 2) {
            addSet({ type: 'poly', points: resultPoly, color: "var(--success)" });
            status.innerHTML = `<strong style="color:var(--success)">Created ${msg}.</strong>${substitutionNote}`;
        } else if (op === 'intersect') {
            status.innerHTML = `<strong style="color:var(--warning)">The selected convex sets have empty intersection.</strong>${substitutionNote}`;
        } else {
            status.innerHTML = `<strong style="color:var(--warning)">The ${op} operation produced no polygon.</strong>${substitutionNote}`;
        }
    }

    let randomState = 0x6d2b79f5;
    function seededRandom() {
        randomState |= 0;
        randomState = (randomState + 0x6d2b79f5) | 0;
        let value = Math.imul(randomState ^ (randomState >>> 15), 1 | randomState);
        value ^= value + Math.imul(value ^ (value >>> 7), 61 | value);
        return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
    }

    function getRandomColor() {
        const colors = ["#3b82f6", "#8b5cf6", "#ec4899", "#f97316", "#14b8a6"];
        return colors[Math.floor(seededRandom() * colors.length)];
    }

    function intersectConvexPolygons(subject, clip) {
        if (!subject?.length || !clip?.length) return [];

        const signedArea = d3.polygonArea(clip);
        const orientation = signedArea >= 0 ? 1 : -1;
        const cross = (a, b, p) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]);
        const inside = (a, b, p) => orientation * cross(a, b, p) >= -1e-9;
        const intersection = (s, e, a, b) => {
            const rx = e[0] - s[0], ry = e[1] - s[1];
            const qx = a[0], qy = a[1];
            const sx = b[0] - a[0], sy = b[1] - a[1];
            const denom = rx * sy - ry * sx;
            if (Math.abs(denom) < 1e-12) return e;
            const t = ((qx - s[0]) * sy - (qy - s[1]) * sx) / denom;
            return [s[0] + t * rx, s[1] + t * ry];
        };

        let output = subject.slice();
        for (let j = 0; j < clip.length && output.length; j++) {
            const a = clip[j];
            const b = clip[(j + 1) % clip.length];
            const input = output;
            output = [];
            let previous = input[input.length - 1];
            for (const current of input) {
                const currentInside = inside(a, b, current);
                const previousInside = inside(a, b, previous);
                if (currentInside) {
                    if (!previousInside) output.push(intersection(previous, current, a, b));
                    output.push(current);
                } else if (previousInside) {
                    output.push(intersection(previous, current, a, b));
                }
                previous = current;
            }
        }
        return output;
    }

    function minkowskiSum(poly1, poly2) {
        const points = [];
        // Treat the canvas center as the coordinate origin. In those centered
        // coordinates, (p1 + p2) maps back to p1 + p2 - origin.
        const origin = [width / 2, height / 2];
        for (const p1 of poly1) {
            for (const p2 of poly2) {
                points.push([p1[0] + p2[0] - origin[0], p1[1] + p2[1] - origin[1]]);
            }
        }
        return d3.polygonHull(points);
    }

    // --- Convexity test: sample chords between sampled boundary points -------
    // The verdict is evidence from a finite sample, not a proof: a dent smaller
    // than the sampling step can slip between the sampled chords.
    const BOUNDARY_SAMPLES = 12;
    const OUTSIDE_TOLERANCE = 0.75;

    function distanceToSegment(p, a, b) {
        const dx = b[0] - a[0];
        const dy = b[1] - a[1];
        const lengthSquared = dx * dx + dy * dy;
        if (lengthSquared < 1e-12) return Math.hypot(p[0] - a[0], p[1] - a[1]);
        let t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / lengthSquared;
        t = Math.max(0, Math.min(1, t));
        return Math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy));
    }

    function isInsideOrOnBoundary(points, p) {
        if (d3.polygonContains(points, p)) return true;
        for (let i = 0; i < points.length; i++) {
            if (distanceToSegment(p, points[i], points[(i + 1) % points.length]) <= OUTSIDE_TOLERANCE) return true;
        }
        return false;
    }

    function sampleBoundary(points, count) {
        const edges = [];
        let total = 0;
        for (let i = 0; i < points.length; i++) {
            const a = points[i];
            const b = points[(i + 1) % points.length];
            const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
            edges.push({ a, b, length });
            total += length;
        }
        if (total < 1e-9) return points.slice();
        const samples = [];
        let edgeIndex = 0;
        let walked = 0;
        for (let k = 0; k < count; k++) {
            const target = (k * total) / count;
            while (edgeIndex < edges.length - 1 && walked + edges[edgeIndex].length < target) {
                walked += edges[edgeIndex].length;
                edgeIndex += 1;
            }
            const edge = edges[edgeIndex];
            const frac = edge.length > 1e-9 ? (target - walked) / edge.length : 0;
            samples.push([edge.a[0] + frac * (edge.b[0] - edge.a[0]), edge.a[1] + frac * (edge.b[1] - edge.a[1])]);
        }
        return samples;
    }

    function convexityReport(points) {
        if (!points || points.length < 3) {
            return { convex: false, sampledChords: 0, failingChords: 0 };
        }
        const samples = sampleBoundary(points, BOUNDARY_SAMPLES);
        let sampledChords = 0;
        let failingChords = 0;
        for (let i = 0; i < samples.length; i++) {
            for (let j = i + 1; j < samples.length; j++) {
                sampledChords += 1;
                let chordStaysInside = true;
                for (const t of [0.25, 0.5, 0.75]) {
                    const p = [
                        samples[i][0] + t * (samples[j][0] - samples[i][0]),
                        samples[i][1] + t * (samples[j][1] - samples[i][1])
                    ];
                    if (!isInsideOrOnBoundary(points, p)) { chordStaysInside = false; break; }
                }
                if (!chordStaysInside) failingChords += 1;
            }
        }
        return { convex: failingChords === 0, sampledChords, failingChords };
    }

    function circleToPolygon(set) {
        const points = [];
        for (let i = 0; i < 64; i++) {
            const a = (i / 64) * Math.PI * 2;
            points.push([set.cx + set.r * Math.cos(a), set.cy + set.r * Math.sin(a)]);
        }
        return points;
    }

    document.getElementById('mode-draw').addEventListener('click', startDrawingMode);
    document.getElementById('mode-add-circle').addEventListener('click', () => {
        addSet({ type: 'circle', cx: width/2 + (seededRandom()-0.5)*50, cy: height/2 + (seededRandom()-0.5)*50, r: 40, color: getRandomColor() });
    });
    document.getElementById('mode-add-square').addEventListener('click', () => {
        const cx = width/2 + (seededRandom()-0.5)*50, cy = height/2 + (seededRandom()-0.5)*50, s = 40;
        addSet({ type: 'poly', points: [[cx-s, cy-s], [cx+s, cy-s], [cx+s, cy+s], [cx-s, cy+s]], color: getRandomColor() });
    });
    document.getElementById('clear-all').addEventListener('click', () => { sets = []; selectedSetIds.clear(); renderSets(); updateStatus(); });
    document.getElementById('apply-op').addEventListener('click', applyOperation);

    createManagedResizeObserver(() => { width = canvas.clientWidth; height = canvas.clientHeight; init(); renderSets(); }).observe(canvas);
    init();
    installWidgetAccessibility(container);
}
