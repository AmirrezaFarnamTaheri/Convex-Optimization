import * as d3 from "../../../../static/lib/d3/d3.esm.js";

function mulberry32(seed) {
  return function random() {
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function normal(random) {
  const u = Math.max(random(), 1e-12); const v = random();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

export function initSgdNoiseLab(containerId) {
  const root = document.getElementById(containerId);
  if (!root) return;
  root.innerHTML = `
    <div class="widget-controls" style="display:flex;gap:1rem;flex-wrap:wrap;align-items:end">
      <label>Step size η <input id="sgd-eta" type="range" min="0.01" max="0.9" step="0.01" value="0.18"><span id="sgd-eta-v">0.18</span></label>
      <label>Noise σ <input id="sgd-sigma" type="range" min="0" max="4" step="0.1" value="1.4"><span id="sgd-sigma-v">1.4</span></label>
      <label>Batch B <input id="sgd-batch" type="range" min="1" max="32" step="1" value="4"><span id="sgd-batch-v">4</span></label>
      <button id="sgd-rerun">Re-run seeded experiment</button>
    </div>
    <div id="sgd-chart"></div><div id="sgd-summary" class="widget-output" aria-live="polite"></div>`;

  const chart = root.querySelector("#sgd-chart");
  const summary = root.querySelector("#sgd-summary");
  const eta = root.querySelector("#sgd-eta"); const sigma = root.querySelector("#sgd-sigma"); const batch = root.querySelector("#sgd-batch");
  const width = 720, height = 330, margin = { top: 24, right: 24, bottom: 42, left: 58 };
  const svg = d3.select(chart).append("svg").attr("width", "100%").attr("viewBox", `0 0 ${width} ${height}`);
  const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
  const innerW = width - margin.left - margin.right, innerH = height - margin.top - margin.bottom;

  function simulate(seedOffset = 0) {
    const alpha = Number(eta.value), s = Number(sigma.value), B = Number(batch.value), T = 80, runs = 24;
    const trajectories = [];
    for (let r = 0; r < runs; r += 1) {
      const random = mulberry32(20260821 + 7919 * r + seedOffset);
      let x = 5;
      const values = [{ t: 0, value: 0.5 * x * x }];
      for (let t = 1; t <= T; t += 1) {
        let noise = 0;
        for (let b = 0; b < B; b += 1) noise += normal(random);
        noise = s * noise / B;
        const stochasticGradient = x + noise;
        x -= alpha * stochasticGradient;
        values.push({ t, value: 0.5 * x * x });
      }
      trajectories.push(values);
    }
    return { trajectories, alpha, s, B, T };
  }

  function render(seedOffset = 0) {
    root.querySelector("#sgd-eta-v").textContent = Number(eta.value).toFixed(2);
    root.querySelector("#sgd-sigma-v").textContent = Number(sigma.value).toFixed(1);
    root.querySelector("#sgd-batch-v").textContent = batch.value;
    const result = simulate(seedOffset);
    const means = d3.range(result.T + 1).map((t) => ({ t, value: d3.mean(result.trajectories, (run) => run[t].value) }));
    const xScale = d3.scaleLinear().domain([0, result.T]).range([0, innerW]);
    const maxY = Math.max(0.2, d3.max(result.trajectories.flat(), (d) => d.value));
    const yScale = d3.scaleLog().domain([1e-4, maxY]).range([innerH, 0]).clamp(true);
    g.selectAll("*").remove();
    g.append("g").attr("transform", `translate(0,${innerH})`).call(d3.axisBottom(xScale));
    g.append("g").call(d3.axisLeft(yScale).ticks(6, ".1e"));
    g.append("text").attr("x", innerW / 2).attr("y", innerH + 36).attr("text-anchor", "middle").attr("fill", "currentColor").text("iteration t");
    g.append("text").attr("transform", "rotate(-90)").attr("x", -innerH / 2).attr("y", -44).attr("text-anchor", "middle").attr("fill", "currentColor").text("objective ½x² (log scale)");
    const line = d3.line().x((d) => xScale(d.t)).y((d) => yScale(Math.max(1e-4, d.value)));
    g.selectAll("path.run").data(result.trajectories.slice(0, 12)).join("path").attr("class", "run").attr("d", line).attr("fill", "none").attr("stroke", "var(--text-muted)").attr("opacity", .22);
    g.append("path").datum(means).attr("d", line).attr("fill", "none").attr("stroke", "var(--brand)").attr("stroke-width", 3);
    const finalMean = means.at(-1).value;
    summary.innerHTML = `Mean final objective: <strong>${finalMean.toExponential(2)}</strong>. The stochastic-gradient noise standard deviation is σ/√B = <strong>${(result.s / Math.sqrt(result.B)).toFixed(3)}</strong>. With a constant step size, the iterates contract rapidly and then fluctuate in a noise floor; increasing B lowers that floor.`;
  }

  let seedOffset = 0;
  [eta, sigma, batch].forEach((el) => el.addEventListener("input", () => render(seedOffset)));
  root.querySelector("#sgd-rerun").addEventListener("click", () => { seedOffset += 104729; render(seedOffset); });
  render();
}
