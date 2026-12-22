// Runs the real Vector Studio design code in the browser (Pyodide), away from the page so swiping stays smooth.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
importScripts(PYODIDE + "pyodide.js");

let py = null;

async function init() {
  postMessage({ type: "progress", text: "Starting Python…", pct: 10 });
  py = await loadPyodide({ indexURL: PYODIDE });
  postMessage({ type: "progress", text: "Loading drawing tools…", pct: 40 });
  await py.loadPackage(["pillow", "pyclipper", "numpy"]);
  postMessage({ type: "progress", text: "Loading designs…", pct: 60 });
  const lr = await fetch("files.json?t=" + Date.now(), { cache: "no-store" }).catch(() => null);
  if (!lr || !lr.ok) throw new Error("Couldn't load files.json");
  const list = (await lr.json()).files;
  const paths = Object.keys(list);
  let done = 0;
  const fetchOne = async (p) => {
    const r = await fetch("../" + p + "?v=" + list[p]);
    if (!r.ok) throw new Error("Couldn't download " + p + " (" + r.status + "). In the repository's Settings > Pages, the source should be the main branch, / (root).");
    const text = new Uint8Array(await r.arrayBuffer());
    const dir = "/home/pyodide/app/" + p.split("/").slice(0, -1).join("/");
    py.FS.mkdirTree(dir);
    py.FS.writeFile("/home/pyodide/app/" + p, text);
    done++;
    if (done % 10 === 0) postMessage({ type: "progress", text: `Loading designs… ${done}/${paths.length}`, pct: 60 + 25 * done / paths.length });
  };
  for (let i = 0; i < paths.length; i += 24) await Promise.all(paths.slice(i, i + 24).map(fetchOne));
  postMessage({ type: "progress", text: "Getting ready…", pct: 85 });
  py.runPython(`
import sys
sys.path.insert(0, "/home/pyodide/app")
from vsg import webgen
`);
  const cat = py.runPython("webgen.catalog()");
  postMessage({ type: "ready", catalog: JSON.parse(cat) });
}

onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === "init") {
      await init();
    } else if (m.type === "make") {
      py.globals.set("_a", [m.category || "", m.style || "", m.seed, JSON.stringify(m.weights || {}), m.turn || 0, m.tilt || 1, JSON.stringify(m.params || {}), m.mood || "random"]);
      const out = py.runPython("webgen.make(*_a)");
      postMessage({ type: "made", id: m.id, data: JSON.parse(out) });
    }
  } catch (err) {
    postMessage({ type: m.type === "init" ? "fatal" : "failed", id: m.id, error: String(err && err.message || err).slice(-400) });
  }
};
