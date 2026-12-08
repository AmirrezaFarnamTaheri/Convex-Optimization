/**
 * Widget: SDP Cone Visualizer
 *
 * Description: Visualizes the cone of positive semidefinite 2x2 symmetric matrices.
 *              A matrix [[x, z], [z, y]] is PSD iff x≥0, y≥0, and xy - z² ≥ 0.
 * Version: 2.0.0
 */
import { createManagedResizeObserver, installThreeCleanup, installWidgetAccessibility, scheduleFrame } from "../../../../static/js/widget-a11y.js";
import * as THREE from "../../../../static/lib/three/three.module.js";
import { OrbitControls } from "../../../../static/lib/three/examples/jsm/controls/OrbitControls.js";

export function initSDPVisualizer(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // --- WIDGET LAYOUT ---
    container.innerHTML = `
        <div class="sdp-visualizer-widget">
            <div id="sdp-scene-container" style="width: 100%; height: 400px; position: relative;">
                <div class="sdp-axis-legend" style="position:absolute;z-index:2;right:.75rem;top:.75rem;padding:.45rem .6rem;border-radius:.45rem;background:rgba(15,23,42,.78);color:#f8fafc;font-size:.78rem;line-height:1.45;pointer-events:none">
                    x = M₁₁<br>y = M₂₂<br>z = M₁₂
                </div>
            </div>
            <div class="widget-controls" style="padding: 15px;">
                <h4>Matrix Controls</h4>
                <div class="control-row">
                    <label for="x-slider">x (M₁₁):</label>
                    <input type="range" id="x-slider" min="0" max="4" step="0.1" value="2">
                </div>
                <div class="control-row">
                    <label for="y-slider">y (M₂₂):</label>
                    <input type="range" id="y-slider" min="0" max="4" step="0.1" value="2">
                </div>
                <div class="control-row">
                    <label for="z-slider">z (M₁₂):</label>
                    <input type="range" id="z-slider" min="-3" max="3" step="0.1" value="1">
                </div>
                <div id="matrix-display" class="widget-output" style="margin-top: 10px;"></div>
            </div>
        </div>
    `;
    const sceneContainer = container.querySelector("#sdp-scene-container");
    const xSlider = container.querySelector("#x-slider");
    const ySlider = container.querySelector("#y-slider");
    const zSlider = container.querySelector("#z-slider");
    const matrixDisplay = container.querySelector("#matrix-display");

    let pointSphere = new THREE.Mesh(
        new THREE.SphereGeometry(0.15, 32, 32),
        new THREE.MeshBasicMaterial({ color: 'red' })
    );

    // --- SCENE SETUP ---
    const scene = new THREE.Scene();
    const bodyStyles = window.getComputedStyle(document.body);
    const bgColor = bodyStyles.getPropertyValue('--color-background') || '#0b0d12';
    scene.background = new THREE.Color(bgColor.trim());

    const camera = new THREE.PerspectiveCamera(60, sceneContainer.clientWidth / sceneContainer.clientHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(sceneContainer.clientWidth, sceneContainer.clientHeight);
    sceneContainer.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    installThreeCleanup(scene, renderer, controls);
    camera.position.set(3, 3, 3);
    controls.target.set(1.5, 1.5, 0);

    scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    const light = new THREE.DirectionalLight(0xffffff, 0.6);
    light.position.set(5, 10, 7.5);
    scene.add(light);

    // --- AXES ---
    const axesHelper = new THREE.AxesHelper(4);
    scene.add(axesHelper);

    // Axis labels are rendered as an HTML overlay; no external font asset is required.


    // --- PSD CONE GEOMETRY ---
    // The surface is xy = z², with x>=0, y>=0.
    const geometry = new THREE.ParametricGeometry((u, v, target) => {
        // Every rank-one PSD matrix can be written as r vvᵀ. With
        // v=(cos θ, sin θ), the boundary satisfies xy-z²=0 exactly.
        const r = 4 * u;
        const theta = 2 * Math.PI * v;
        const c = Math.cos(theta);
        const s = Math.sin(theta);
        target.set(r * c * c, r * s * s, r * c * s);
    }, 48, 72);

    const material = new THREE.MeshStandardMaterial({
        color: 'cyan',
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.8
    });
    const surface = new THREE.Mesh(geometry, material);
    scene.add(surface);
    scene.add(pointSphere);

    const style = getComputedStyle(document.documentElement);
    const successColor = style.getPropertyValue('--color-success').trim() || '#22c55e';
    const dangerColor = style.getPropertyValue('--color-danger').trim() || '#ef4444';

    function renderFrame() {
        // Do not call controls.update() here: OrbitControls dispatches 'change'
        // from update(), and 'change' is wired to this very function, so calling it
        // recursed until the stack overflowed.
        renderer.render(scene, camera);
    }

    function updatePoint() {
        const x = +xSlider.value;
        const y = +ySlider.value;
        const z = +zSlider.value;
        pointSphere.position.set(x, y, z);
        const det = x * y - z * z;
        // [[x, z], [z, y]] is PSD iff x >= 0, y >= 0 and xy - z^2 >= 0. The first two
        // conditions are not implied by det >= 0, so they must be tested explicitly.
        const inConeBounds = x >= 0 && y >= 0;
        const isPSD = inConeBounds && det >= 0;
        pointSphere.material.color.set(isPSD ? successColor : dangerColor);

        matrixDisplay.innerHTML = `
            <p>M = <span class="matrix">[[${x.toFixed(1)}, ${z.toFixed(1)}], [${z.toFixed(1)}, ${y.toFixed(1)}]]</span></p>
            <p>Determinant: <strong>${det.toFixed(2)}</strong></p>
            <p>Status: <strong style="color: ${isPSD ? successColor : dangerColor}">${isPSD ? 'Positive Semidefinite (x ≥ 0, y ≥ 0, xy − z² ≥ 0)' : 'Not PSD'}</strong></p>
        `;
        renderFrame();
    }

    xSlider.addEventListener('input', updatePoint);
    ySlider.addEventListener('input', updatePoint);
    zSlider.addEventListener('input', updatePoint);

    // --- ANIMATION & RESIZE ---
    // scheduleFrame() returns null when prefers-reduced-motion is set, so the loop stops
    // after one frame; every state change therefore renders directly via renderFrame().
    function animate() {
        scheduleFrame(animate);
        renderFrame();
    }

    controls.addEventListener('change', renderFrame);

    createManagedResizeObserver(() => {
        camera.aspect = sceneContainer.clientWidth / sceneContainer.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(sceneContainer.clientWidth, sceneContainer.clientHeight);
    }).observe(sceneContainer);

    updatePoint();
    animate();
    installWidgetAccessibility(container);
}
