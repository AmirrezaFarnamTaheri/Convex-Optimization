import { PYODIDE_CDN_URL } from './constants.js';

let pyodidePromise = null;
const loadedPackages = new Set();
const LOCAL_BASE_URL = new URL('../lib/pyodide/', import.meta.url).href;
const LOCAL_LOADER_URL = new URL('../lib/pyodide/pyodide.js', import.meta.url).href;

async function scriptLoad(url) {
  if (globalThis.loadPyodide) return;
  if (typeof document === 'undefined') {
    throw new Error('Pyodide can only be initialized in a browser document.');
  }
  await new Promise((resolve, reject) => {
    const existing = [...document.scripts].find((script) => script.src === url);
    const script = existing || document.createElement('script');
    if (!existing) {
      script.src = url;
      script.defer = true;
      script.dataset.convexPyodideLoader = 'true';
      document.head.appendChild(script);
    }
    if (globalThis.loadPyodide) {
      resolve();
      return;
    }
    script.addEventListener('load', resolve, { once: true });
    script.addEventListener('error', () => reject(new Error(`Failed to load Pyodide loader: ${url}`)), { once: true });
  });
}

async function localRuntimeAvailable() {
  if (typeof fetch !== 'function') return false;
  const required = ['pyodide.asm.wasm', 'python_stdlib.zip'];
  try {
    const results = await Promise.all(required.map(async (name) => {
      const response = await fetch(new URL(name, LOCAL_BASE_URL), { method: 'HEAD', cache: 'no-store' });
      const size = Number(response.headers.get('content-length') || '0');
      return response.ok && size > 0;
    }));
    return results.every(Boolean);
  } catch {
    return false;
  }
}

async function createPyodide() {
  try {
    await scriptLoad(LOCAL_LOADER_URL);
  } catch {
    await scriptLoad(new URL('pyodide.js', PYODIDE_CDN_URL).href);
  }

  if (!globalThis.loadPyodide) {
    throw new Error('Pyodide loader is unavailable. Run tools/download_assets.py for offline use or enable network access.');
  }

  const indexURL = await localRuntimeAvailable() ? LOCAL_BASE_URL : PYODIDE_CDN_URL;
  return globalThis.loadPyodide({ indexURL });
}

async function ensurePackages(pyodide, packages) {
  const requested = [...new Set(packages)].filter(Boolean);
  const missing = requested.filter((name) => !loadedPackages.has(name));
  if (missing.length === 0) return;
  await pyodide.loadPackage(missing);
  missing.forEach((name) => loadedPackages.add(name));
}

/**
 * Return the shared Pyodide runtime and guarantee that the requested packages
 * are loaded. The Lite distribution falls back to the pinned CDN when the
 * optional offline runtime payload has not been downloaded.
 */
export async function getPyodide(packages = []) {
  if (!pyodidePromise) pyodidePromise = createPyodide();
  const pyodide = await pyodidePromise;
  await ensurePackages(pyodide, packages);
  return pyodide;
}

export async function runPythonAsync(code, context = {}, packages = []) {
  const py = await getPyodide(packages);
  for (const [key, value] of Object.entries(context)) py.globals.set(key, value);
  try {
    return await py.runPythonAsync(code);
  } finally {
    for (const key of Object.keys(context)) py.globals.delete(key);
  }
}
