/** Shared accessibility, motion, and lifecycle helpers for interactive teaching widgets. */
const managedObservers = new Set();
const managedMutationObservers = new Set();
const managedFrames = new Set();
const managedCleanups = new Set();
let cleanupInstalled = false;

function installCleanup() {
    if (cleanupInstalled) return;
    cleanupInstalled = true;
    const cleanup = () => {
        for (const observer of managedObservers) observer.disconnect();
        managedObservers.clear();
        for (const observer of managedMutationObservers) observer.disconnect();
        managedMutationObservers.clear();
        for (const frame of managedFrames) cancelAnimationFrame(frame);
        managedFrames.clear();
        for (const cleanupFn of managedCleanups) {
            try { cleanupFn(); } catch (error) { console.warn("Widget cleanup failed", error); }
        }
        managedCleanups.clear();
    };
    window.addEventListener("pagehide", cleanup, { once: false });
}

export function registerCleanup(cleanupFn) {
    installCleanup();
    managedCleanups.add(cleanupFn);
    return cleanupFn;
}

/** Dispose a Three.js scene and its controls/renderer when the page is left. */
export function installThreeCleanup(scene, renderer, controls = null) {
    return registerCleanup(() => {
        scene?.traverse?.(object => {
            object.geometry?.dispose?.();
            const materials = Array.isArray(object.material) ? object.material : object.material ? [object.material] : [];
            for (const material of materials) {
                for (const value of Object.values(material)) {
                    if (value?.isTexture) value.dispose?.();
                }
                material.dispose?.();
            }
        });
        controls?.dispose?.();
        renderer?.dispose?.();
        renderer?.forceContextLoss?.();
        renderer?.domElement?.remove?.();
    });
}

export function createManagedResizeObserver(callback) {
    installCleanup();
    const observer = new ResizeObserver(callback);
    managedObservers.add(observer);
    return observer;
}

/**
 * Schedule one animation frame unless the user has requested reduced motion.
 * Animation loops that call scheduleFrame recursively will render the current
 * frame and then stop when reduced motion is enabled.
 */
export function scheduleFrame(callback) {
    installCleanup();
    if (prefersReducedMotion()) return null;
    const id = requestAnimationFrame(time => {
        managedFrames.delete(id);
        callback(time);
    });
    managedFrames.add(id);
    return id;
}

export function prefersReducedMotion() {
    return window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;
}

export function motionDuration(milliseconds) {
    return prefersReducedMotion() ? 0 : milliseconds;
}

function labelTextFor(control) {
    if (control.labels?.length) return [...control.labels].map(label => label.textContent.trim()).filter(Boolean).join(" ");
    const wrapper = control.closest("label");
    if (wrapper) return wrapper.textContent.trim();
    return control.getAttribute("name") || control.id || control.tagName.toLowerCase();
}

function normalizeControls(container) {
    container.querySelectorAll("button").forEach(button => {
        if (!button.hasAttribute("type")) button.type = "button";
    });
    container.querySelectorAll("input, select, textarea").forEach(control => {
        if (!control.hasAttribute("aria-label") && !control.hasAttribute("aria-labelledby")) {
            const text = labelTextFor(control);
            if (text) control.setAttribute("aria-label", text.replace(/\s+/g, " "));
        }
    });
    container.querySelectorAll(".widget-output, [id$='-display'], [id$='-result'], [id$='-status']").forEach(output => {
        if (!output.hasAttribute("aria-live")) output.setAttribute("aria-live", "polite");
        if (!output.hasAttribute("role")) output.setAttribute("role", "status");
    });
    container.querySelectorAll("svg").forEach(svg => {
        if (!svg.hasAttribute("role")) svg.setAttribute("role", "img");
        if (!svg.hasAttribute("aria-label") && !svg.hasAttribute("aria-labelledby")) {
            svg.setAttribute("aria-label", "Interactive mathematical visualization");
        }
    });
}

function makeAnnouncer(target) {
    const announce = document.createElement("span");
    announce.className = "sr-only";
    announce.setAttribute("aria-live", "polite");
    target.parentElement?.appendChild(announce);
    return announce;
}

function installKeyboardPointer(target, descriptionId) {
    if (!target || target.dataset.keyboardPointerInstalled === "true") return;
    target.dataset.keyboardPointerInstalled = "true";
    target.setAttribute("tabindex", "0");
    target.setAttribute("role", "application");
    if (descriptionId) target.setAttribute("aria-describedby", descriptionId);
    const parent = target.closest("svg") || target;
    if (!parent.hasAttribute("aria-label")) parent.setAttribute("aria-label", "Interactive point plane");

    let ux = 0.5;
    let uy = 0.5;
    const announce = makeAnnouncer(target);

    target.addEventListener("keydown", event => {
        const step = event.shiftKey ? 0.01 : 0.05;
        if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) {
            event.preventDefault();
            if (event.key === "ArrowLeft") ux = Math.max(0, ux - step);
            if (event.key === "ArrowRight") ux = Math.min(1, ux + step);
            if (event.key === "ArrowUp") uy = Math.max(0, uy - step);
            if (event.key === "ArrowDown") uy = Math.min(1, uy + step);
            announce.textContent = `Keyboard cursor ${Math.round(ux * 100)} percent across, ${Math.round((1 - uy) * 100)} percent up.`;
            return;
        }
        if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            const rect = target.getBoundingClientRect();
            const clientX = rect.left + ux * rect.width;
            const clientY = rect.top + uy * rect.height;
            target.dispatchEvent(new MouseEvent("click", { bubbles: true, clientX, clientY, view: window }));
            announce.textContent = "Point action applied at the keyboard cursor.";
        }
    });
}

/**
 * Add arrow-key control to a D3 selection that is also draggable with a pointer.
 * onNudge receives (dx, dy, datum, element, event). dx/dy use the caller's data units.
 */
export function keyboardNudge(label, onNudge, { step = 0.1, shiftMultiplier = 5 } = {}) {
    return selection => {
        selection
            .attr("tabindex", 0)
            .attr("role", "slider")
            .attr("aria-label", typeof label === "function" ? label : String(label))
            .on("keydown.keyboard-nudge", function (event, datum) {
                let dx = 0;
                let dy = 0;
                const amount = step * (event.shiftKey ? shiftMultiplier : 1);
                if (event.key === "ArrowLeft") dx = -amount;
                else if (event.key === "ArrowRight") dx = amount;
                else if (event.key === "ArrowUp") dy = amount;
                else if (event.key === "ArrowDown") dy = -amount;
                else return;
                event.preventDefault();
                onNudge(dx, dy, datum, this, event);
            });
    };
}

/** Update an accessible draggable handle after its mathematical state changes. */
export function setHandleValue(element, text) {
    if (element) element.setAttribute("aria-valuetext", text);
}

/**
 * Apply dynamic accessibility after a widget has created its controls.
 * keyboardPointerTarget may be an SVG overlay receiving the widget's click handler.
 */
export function installWidgetAccessibility(container, { keyboardPointerTarget = null, descriptionId = null } = {}) {
    installCleanup();
    normalizeControls(container);
    installKeyboardPointer(keyboardPointerTarget, descriptionId);
    const observer = new MutationObserver(() => normalizeControls(container));
    observer.observe(container, { childList: true, subtree: true });
    managedMutationObservers.add(observer);
}
