// Runs the real Vector Studio design code in the browser (Pyodide), away from the page so swiping stays smooth.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
importScripts(PYODIDE + "pyodide.js");

let py = null;
const log = (t) => postMessage({ type: "log", text: t });

// Download a file, giving up on a connection that goes quiet (no bytes for a while) and trying again: one hung
// request must never leave the page waiting for ever.
async function grab(url, opts, quiet = 12000, tries = 4) {
  for (let k = 1; ; k++) {
    const ac = new AbortController();
    let timer = setTimeout(() => ac.abort(), quiet);
    const alive = () => { clearTimeout(timer); timer = setTimeout(() => ac.abort(), quiet); };
    try {
      const r = await fetch(url, Object.assign({ signal: ac.signal }, opts));
      if (!r.ok) throw Object.assign(new Error("Couldn't download " + url.split("?")[0] + " (" + r.status + ")"), { fatal: r.status === 404 });
      alive();
      const rd = r.body.getReader(), parts = [];
      let n = 0;
      for (;;) {
        const { done, value } = await rd.read();
        if (done) break;
        alive();
        parts.push(value); n += value.length;
      }
      const out = new Uint8Array(n);
      let at = 0;
      for (const p of parts) { out.set(p, at); at += p.length; }
      return out;
    } catch (err) {
      const why = ac.signal.aborted ? "stalled" : String(err && err.message || err);
      log("download " + url.split("?")[0] + " try " + k + ": " + why);
      if (err.fatal || k >= tries) throw new Error("Couldn't download " + url.split("?")[0] + ": " + why + ". Check the connection and try again.");
      await new Promise((ok) => setTimeout(ok, 400 * k));
    } finally { clearTimeout(timer); }
  }
}

async function init() {
  postMessage({ type: "progress", text: "Starting Python…", pct: 10 });
  py = await loadPyodide({ indexURL: PYODIDE });
  postMessage({ type: "progress", text: "Loading drawing tools…", pct: 40 });
  await py.loadPackage(["pillow", "pyclipper", "numpy"]);
  postMessage({ type: "progress", text: "Loading designs…", pct: 60 });
  const meta = JSON.parse(new TextDecoder().decode(await grab("files.json?t=" + Date.now(), { cache: "no-store" })));
  const list = meta.files;
  log("design code build " + meta.build);
  const paths = Object.keys(list);
  let done = 0;
  const fetchOne = async (p) => {
    const text = await grab("../" + p + "?v=" + list[p]);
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
      py.globals.set("_a", [m.category || "", m.style || "", m.seed, JSON.stringify(m.weights || {}), m.turn || 0, m.tilt || 1, JSON.stringify(m.params || {}), m.mood || "random", m.w || 0, m.h || 0, !!m.wall, JSON.stringify(m.seen || []), m.find || ""]);
      const out = py.runPython("webgen.make(*_a)");
      postMessage({ type: "made", id: m.id, data: JSON.parse(out) });
    } else if (m.type === "find") {
      py.globals.set("_a", [m.find || "", !!m.wall]);
      postMessage({ type: "found", find: m.find, data: JSON.parse(py.runPython("webgen.look(*_a)")) });
    }
  } catch (err) {
    postMessage({ type: m.type === "init" ? "fatal" : "failed", id: m.id, error: String(err && err.message || err).slice(-400) });
  }
};
