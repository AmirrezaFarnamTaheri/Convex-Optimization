import * as d3 from "../../../../static/lib/d3/d3.esm.js";

function lossSequence(kind, T) {
  if (kind === "alternating") return d3.range(T).map((t) => (t % 2 === 0 ? -1 : 1));
  if (kind === "blocks") return d3.range(T).map((t) => (Math.floor(t / 12) % 2 === 0 ? 1 : -1));
  return d3.range(T).map((t) => 0.65 + 0.35 * Math.sin(t * 0.31));
}
const clamp = (x) => Math.max(-1, Math.min(1, x));

function simulate(kind, T, eta) {
  const gradients = lossSequence(kind, T);
  let xOgd = 0, cumulativeGradient = 0, lossOgd = 0, lossFtl = 0;
  const out = [];
  for (let t = 0; t < T; t += 1) {
    // FTL minimizes the sum of prior linear losses. The -1 tie break exposes
    // the classic instability on alternating linear losses.
    const xFtl = cumulativeGradient > 0 ? -1 : cumulativeGradient < 0 ? 1 : -1;
    const g = gradients[t];
    lossOgd += g * xOgd;
    lossFtl += g * xFtl;
    cumulativeGradient += g;
    const bestFixedLoss = -Math.abs(cumulativeGradient);
    out.push({ t: t + 1, ogd: lossOgd - bestFixedLoss, ftl: lossFtl - bestFixedLoss });
    xOgd = clamp(xOgd - eta * g);
  }
  return out;
}

export function initOnlineRegretLab(containerId) {
  const root = document.getElementById(containerId);
  if (!root) return;
  root.innerHTML = `
    <div class="widget-controls" style="display:flex;gap:1rem;flex-wrap:wrap;align-items:end">
      <label>Loss sequence <select id="regret-kind"><option value="alternating">alternating ±x</option><option value="blocks">block switches</option><option value="drift">smooth drift</option></select></label>
      <label>OGD η <input id="regret-eta" type="range" min="0.02" max="0.7" step="0.01" value="0.18"><span id="regret-eta-v">0.18</span></label>
      <label>Rounds T <input id="regret-T" type="range" min="20" max="200" step="10" value="120"><span id="regret-T-v">120</span></label>
    </div><div id="regret-chart"></div><div id="regret-summary" class="widget-output" aria-live="polite"></div>`;
  const kind = root.querySelector("#regret-kind"), eta = root.querySelector("#regret-eta"), rounds = root.querySelector("#regret-T"), summary = root.querySelector("#regret-summary");
  const width = 720, height = 330, margin = { top: 28, right: 25, bottom: 42, left: 58 };
  const svg = d3.select(root.querySelector("#regret-chart")).append("svg").attr("width", "100%").attr("viewBox", `0 0 ${width} ${height}`);
  const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`), innerW = width - 83, innerH = height - 70;
  function render() {
    const T = Number(rounds.value), step = Number(eta.value); root.querySelector("#regret-eta-v").textContent = step.toFixed(2); root.querySelector("#regret-T-v").textContent = T;
    const data = simulate(kind.value, T, step), yMax = Math.max(1, d3.max(data, (d) => Math.max(d.ogd, d.ftl)));
    const xs = d3.scaleLinear().domain([1, T]).range([0, innerW]), ys = d3.scaleLinear().domain([0, yMax * 1.05]).nice().range([innerH, 0]);
    g.selectAll("*").remove(); g.append("g").attr("transform", `translate(0,${innerH})`).call(d3.axisBottom(xs)); g.append("g").call(d3.axisLeft(ys));
    const line = (field) => d3.line().x((d) => xs(d.t)).y((d) => ys(d[field]));
    g.append("path").datum(data).attr("d", line("ogd")).attr("fill", "none").attr("stroke", "var(--brand)").attr("stroke-width", 3);
    g.append("path").datum(data).attr("d", line("ftl")).attr("fill", "none").attr("stroke", "var(--warning, #e3b341)").attr("stroke-width", 2.5);
    g.append("text").attr("x", 12).attr("y", 14).attr("fill", "var(--brand)").text("OGD regret"); g.append("text").attr("x", 112).attr("y", 14).attr("fill", "var(--warning, #e3b341)").text("FTL regret");
    g.append("text").attr("x", innerW / 2).attr("y", innerH + 36).attr("text-anchor", "middle").attr("fill", "currentColor").text("round t");
    const last = data.at(-1); summary.innerHTML = `Final regret: OGD <strong>${last.ogd.toFixed(2)}</strong>, FTL <strong>${last.ftl.toFixed(2)}</strong>. Regret compares each learner with the best single decision in hindsight. On the alternating linear sequence, the explicit FTL tie rule makes the instability visible; OGD moves gradually because projection and its step size limit each reaction.`;
  }
  [kind, eta, rounds].forEach((el) => el.addEventListener("input", render)); render();
}
