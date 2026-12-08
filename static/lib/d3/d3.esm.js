/**
 * Local ESM bridge for the vendored D3 v7 UMD bundle.
 *
 * The previous jsDelivr +esm snapshot re-exported /npm/... URLs. Those URLs
 * resolve against the course's local origin and break every module that imports
 * this file. This bridge loads the complete local d3.min.js bundle once and
 * exposes the D3 symbols used by the course widgets as real ESM exports.
 */
const d3BundleUrl = new URL('./d3.min.js', import.meta.url).href;

async function ensureD3() {
  if (globalThis.d3) return globalThis.d3;
  if (typeof document === 'undefined') {
    throw new Error('D3 browser runtime requires a document.');
  }

  const marker = 'data-convex-d3-runtime';
  let script = document.querySelector(`script[${marker}]`);
  if (!script) {
    script = document.createElement('script');
    script.src = d3BundleUrl;
    script.async = false;
    script.setAttribute(marker, '');
    document.head.appendChild(script);
  }

  if (!globalThis.d3) {
    await new Promise((resolve, reject) => {
      if (globalThis.d3) {
        resolve();
        return;
      }
      script.addEventListener('load', resolve, { once: true });
      script.addEventListener('error', () => reject(new Error(`Failed to load local D3 bundle: ${d3BundleUrl}`)), { once: true });
    });
  }

  if (!globalThis.d3) {
    throw new Error('Local D3 bundle loaded without exposing globalThis.d3.');
  }
  return globalThis.d3;
}

const d3 = await ensureD3();

export const area = d3.area;
export const axisBottom = d3.axisBottom;
export const axisLeft = d3.axisLeft;
export const contours = d3.contours;
export const curveLinearClosed = d3.curveLinearClosed;
export const drag = d3.drag;
export const easeLinear = d3.easeLinear;
export const extent = d3.extent;
export const geoIdentity = d3.geoIdentity;
export const geoPath = d3.geoPath;
export const geoTransform = d3.geoTransform;
export const group = d3.group;
export const interpolateCividis = d3.interpolateCividis;
export const interpolateRdBu = d3.interpolateRdBu;
export const line = d3.line;
export const max = d3.max;
export const mean = d3.mean;
export const pointer = d3.pointer;
export const polygonCentroid = d3.polygonCentroid;
export const polygonContains = d3.polygonContains;
export const polygonHull = d3.polygonHull;
export const range = d3.range;
export const scaleBand = d3.scaleBand;
export const scaleDiverging = d3.scaleDiverging;
export const scaleLinear = d3.scaleLinear;
export const scaleLog = d3.scaleLog;
export const scaleSequential = d3.scaleSequential;
export const select = d3.select;
export const shuffle = d3.shuffle;
export const sum = d3.sum;
export const version = d3.version;
export default d3;
