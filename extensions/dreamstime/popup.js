const $ = (id) => document.getElementById(id);
const send = (m) => browser.runtime.sendMessage(m);

const ORIGINS = ["https://*.dreamstime.com/*", "http://127.0.0.1/*", "https://submit.shutterstock.com/*"];
async function checkPerm() {
  const ok = await browser.permissions.contains({ origins: ORIGINS });
  $("perm").style.display = ok ? "none" : "block";
}
$("allow").onclick = async () => {
  try { await browser.permissions.request({ origins: ORIGINS }); } catch (e) { $("run").textContent = "Firefox said: " + e.message; }
  checkPerm(); refresh();
};
checkPerm();

async function refresh() {
  const s = await send({ type: "status" });
  if (document.activeElement !== $("code")) $("code").value = s.code || "";
  $("connect").textContent = s.vs ? "Connected \u2713 (connect again)" : "Connect to Vector Studio";
  $("connect").classList.toggle("go", !s.vs);
  $("auto").checked = !!s.autoWeekly;
  $("ssauto").checked = s.ssAuto !== false;
  $("ssopen").checked = s.ssOpen !== false;
  $("ss").textContent = s.vs ? (s.vs.ss_queued ? `Shutterstock: ${s.vs.ss_queued} CSV waiting to be applied` :
    "Shutterstock: no CSV waiting") + (s.vs.ss_last ? ` | last: ${s.vs.ss_last.result} (${s.vs.ss_last.at})` : "") : "";
  const vs = $("vs");
  if (s.vs) {
    vs.className = s.vs.dreamstime_login ? "ok" : "warn";
    vs.textContent = `Vector Studio ${s.vs.version} connected | ${s.vs.unsent} unsent Dreamstime designs` +
      (s.vs.dreamstime_login ? "" : " | add your Dreamstime FTP login in Vector Studio");
  } else {
    vs.className = "warn";
    vs.textContent = s.vsError || "Vector Studio isn't connected.";
  }
  const w = s.week;
  $("week").textContent = w ? `Week: ${w.left ?? "?"} of ${w.limit ?? "?"} left | ${w.ready ?? "?"} ready | ${w.unfinished ?? "?"} unfinished` +
    ` (read ${new Date(w.at).toLocaleTimeString()})` : "Open Dreamstime's Upload page once to read your week.";
  $("run").textContent = s.run ? `Running: ${s.run.mode === "fill" ? "Fill my week" : "Submit ready"} | ${s.run.phase} | ${s.run.submitted} submitted` : "";
  const job = s.run && s.run.mode === "fill" && s.run.phase !== "measure" ? await send({ type: "job" }) : null;
  VSProgress.render($("prog"), s.run, job);
  const p = s.pick || {};
  const bits = [p.categories ? p.categories.length + " categories" : "all categories",
    p.batches ? p.batches.length + " batches" : "all batches", p.order || "newest"];
  if (Number(p.maxPerRun) > 0) bits.push("max " + p.maxPerRun + " per run");
  if (Number(p.reserve) > 0) bits.push(p.reserve + " kept free");
  $("pickinfo").textContent = "(" + bits.join(", ") + ")";
  $("log").textContent = (s.log || []).slice(-25).join("\n");
  $("log").scrollTop = 1e6;
}

$("connect").onclick = async () => {
  $("connect").disabled = true;
  $("pairmsg").className = "";
  $("pairmsg").textContent = "Click Yes in the Vector Studio window...";
  const r = await send({ type: "pair" });
  $("connect").disabled = false;
  $("pairmsg").className = r.ok ? "ok" : "warn";
  $("pairmsg").textContent = r.ok ? "Connected." : r.error;
  refresh();
};
// a typed or pasted code counts straight away (no Save needed)
$("code").addEventListener("input", async () => {
  const v = $("code").value.trim().toUpperCase();
  if (/^[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}$/.test(v)) { await send({ type: "saveSettings", settings: { code: v } }); refresh(); }
});

$("save").onclick = async () => {
  await send({ type: "saveSettings", settings: { code: $("code").value.trim().toUpperCase(), autoWeekly: $("auto").checked,
    ssAuto: $("ssauto").checked, ssOpen: $("ssopen").checked } });
  $("saved").textContent = "Saved";
  setTimeout(() => ($("saved").textContent = ""), 1500);
  refresh();
};
$("fill").onclick = async () => { const r = await send({ type: "start", mode: "fill" }); if (!r.ok) $("run").textContent = r.error; else refresh(); };
$("submit").onclick = async () => { const r = await send({ type: "start", mode: "submit" }); if (!r.ok) $("run").textContent = r.error; else refresh(); };
$("stop").onclick = async () => { await send({ type: "stop" }); refresh(); };

$("choose").onclick = (e) => { e.preventDefault(); browser.runtime.openOptionsPage(); window.close(); };
refresh();
setInterval(refresh, 3000);
