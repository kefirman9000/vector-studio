/* Vector Studio for Dreamstime: background.
   Talks to Vector Studio's local link (127.0.0.1:47823, pairing code) and keeps the run's state, so the upload
   page can reload between steps and carry on.

   A run ("Fill my week"):
     1. the upload page reports the week: limit, left, ready-to-submit, unfinished
     2. Vector Studio is asked for (left - kept free) designs: unsent ones, plus new ones it makes; FTP, then the CSV
     3. the page reloads every 2 minutes until Vector Studio says the CSV went in (+ a minute for Dreamstime to apply it)
     4. the page presses Dreamstime's own "Submit completed" + Confirm, reloads, and repeats until the week is used
   "Submit ready now" starts at step 4. */

const PORTS = [47823, 47824, 47825, 47826, 47827];   // Vector Studio moves up if 47823 is taken
let port = null;                                       // the one that answered last
const UPLOAD_URL = "https://www.dreamstime.com/upload";

const defaults = {
  code: "",
  autoWeekly: false,
  run: null,            // {mode: "fill"|"submit", phase, startedAt, submitted, designs, csvAt, target}
  // what to upload (the options page): categories/batches null = all
  pick: { categories: null, batches: null, order: "newest", singles: true, seasonal: "any", maxPerRun: 0, reserve: 0, make: true },
  week: null,           // last numbers read on the page {limit, left, ready, unfinished, at}
  log: [],
  lastAutoWeek: "",
  ssAuto: true,         // apply Vector Studio's Shutterstock CSV on the Submit page by itself
  ssOpen: true          // and open the Submit page (in the background) when one is due
};
const SS_SUBMIT_URL = "https://submit.shutterstock.com/portfolio/not_submitted/photo";

async function get() {
  const s = await browser.storage.local.get(defaults);
  return { ...defaults, ...s };
}
async function set(obj) { await browser.storage.local.set(obj); }

async function log(msg) {
  const s = await get();
  const line = new Date().toLocaleTimeString() + "  " + msg;
  const lg = [...s.log, line].slice(-60);
  await set({ log: lg });
  if (s.code) link("/dreamstime/report", { log: lg.slice(-40) }).catch(() => {});   // so Vector Studio's report has it
}

function timeout(ms) { const c = new AbortController(); setTimeout(() => c.abort(), ms); return c.signal; }

/* Finds Vector Studio: the last port that worked first, then the others. Returns the base URL or null, plus why. */
async function findVS() {
  const order = port ? [port, ...PORTS.filter((p) => p !== port)] : PORTS;
  let sawOld = false;
  for (const p of order) {
    try {
      const r = await fetch(`http://127.0.0.1:${p}/hello`, { cache: "no-store", signal: timeout(2500) });
      if (r.ok) {
        const j = await r.json().catch(() => ({}));
        if (j.app === "Vector Studio") { port = p; return { base: `http://127.0.0.1:${p}`, hello: j }; }
      } else if (r.status === 401) {
        sawOld = true;       // Vector Studio 1.79-1.80: no /hello yet, but it's there
        port = p; return { base: `http://127.0.0.1:${p}`, hello: { app: "Vector Studio", version: "older" } };
      }
    } catch (e) { /* nothing on this port */ }
  }
  return { base: null, old: sawOld };
}

async function permOk() {
  try { return await browser.permissions.contains({ origins: ["http://127.0.0.1/*"] }) ||
    await browser.permissions.contains({ origins: ["http://127.0.0.1:47823/*"] }); } catch (e) { return true; }
}

async function link(path, body) {
  const { code } = await get();
  const vs = await findVS();
  if (!vs.base) {
    throw new Error("Vector Studio isn't open (or its link is off). Start Vector Studio on this computer; " +
      "its Upload › Dreamstime tab says whether the link is on.");
  }
  if (!code) throw new Error("Not connected yet: press 'Connect to Vector Studio' in this extension's popup.");
  let r;
  try {
    r = await fetch(vs.base + path, {
      method: body === undefined ? "GET" : "POST",
      headers: { "X-VS-Code": code, "X-VS-Ext": browser.runtime.getManifest().version, "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store"
    });
  } catch (e) {
    port = null;
    throw new Error((await permOk()) ? "Vector Studio stopped answering. Is it still open?"
      : "Firefox is blocking the link: open the extension popup and press 'Allow access'.");
  }
  const j = await r.json().catch(() => ({}));
  if (r.status === 401) throw new Error("The pairing code doesn't match this Vector Studio: press 'Connect to Vector Studio' in the popup again.");
  if (!r.ok && r.status !== 409) throw new Error(j.error || ("Vector Studio said " + r.status));
  return j;
}

/* One-click pairing: Vector Studio shows an Allow / Deny window; Allow hands back the code. */
async function pair() {
  const vs = await findVS();
  if (!vs.base) return { ok: false, error: "Vector Studio isn't open. Start it, then press Connect again." };
  if (vs.hello.version === "older") return { ok: false, error: "This Vector Studio is too old for one-click connect: update it, or type the pairing code from its Upload › Dreamstime tab." };
  let r;
  try { r = await (await fetch(vs.base + "/pair", { method: "POST", cache: "no-store" })).json(); }
  catch (e) { return { ok: false, error: "Couldn't ask Vector Studio: " + e.message }; }
  if (!r.id) return { ok: false, error: r.error || "Vector Studio didn't answer the request." };
  await log("Asked Vector Studio to connect: click Yes in its window.");
  const end = Date.now() + 120000;
  while (Date.now() < end) {
    await new Promise((res) => setTimeout(res, 1000));
    let a;
    try { a = await (await fetch(`${vs.base}/pair?id=${r.id}`, { cache: "no-store" })).json(); } catch (e) { continue; }
    if (a.state === "allowed" && a.code) { await set({ code: a.code }); await log("Connected to Vector Studio " + vs.hello.version + "."); return { ok: true }; }
    if (a.state === "denied") return { ok: false, error: "Vector Studio said No." };
    if (a.state === "unknown") return { ok: false, error: "Vector Studio was closed or restarted. Press Connect again." };
  }
  return { ok: false, error: "No answer in Vector Studio after 2 minutes. Press Connect again and click Yes there." };
}

// Dreamstime's week starts on Sunday.
function weekKey(d = new Date()) {
  const s = new Date(d); s.setHours(0, 0, 0, 0); s.setDate(s.getDate() - s.getDay());
  return s.toISOString().slice(0, 10);
}

async function startRun(mode, auto = false) {
  const s = await get();
  if (s.run) return { ok: false, error: "A run is already going. Stop it first." };
  await set({ run: { mode, auto, phase: mode === "fill" ? "measure" : "submit", startedAt: Date.now(), submitted: 0, designs: 0 } });
  await log(mode === "fill" ? "Fill my week: started." : "Submit ready files: started.");
  await openUploadTab();
  return { ok: true };
}

async function stopRun(reason) {
  const s = await get();
  if (s.run && s.run.mode === "fill" && ["uploading", "waiting"].includes(s.run.phase)) {
    try { await link("/dreamstime/stop", {}); } catch (e) { /* not running */ }
  }
  await set({ run: null });
  await log("Stopped" + (reason ? ": " + reason : "."));
}

async function openUploadTab(active = true) {
  const tabs = await browser.tabs.query({ url: "*://*.dreamstime.com/upload*" });
  if (tabs.length) {
    await browser.tabs.reload(tabs[0].id);
    if (active) await browser.tabs.update(tabs[0].id, { active: true });
    return tabs[0].id;
  }
  const t = await browser.tabs.create({ url: UPLOAD_URL, active });
  return t.id;
}

/* The page asks what to do after reading the week's numbers. Returns {action, ...}. */
/* An automatic weekly run that sent and submitted nothing doesn't use up the week's turn: it tries again later. */
async function endRun() {
  const s = await get();
  const r = s.run;
  await set({ run: null, ...(r && r.auto && !r.designs && !r.submitted ? { lastAutoWeek: "" } : {}) });
}

async function nextStep(week) {
  let s = await get();
  await set({ week: { ...week, at: Date.now() } });
  link("/dreamstime/report", { limit: week.limit, left: week.left, ready: week.ready, unfinished: week.unfinished,
    log: (s.log || []).slice(-40) }).catch(() => {});
  const run = s.run;
  if (!run) return { action: "idle" };
  if (week.captcha) return { action: "captcha" };
  if (week.left !== null && week.left <= 0) {
    await log(`Week is full (${week.limit ?? "?"} per week). Done.`);
    await endRun();
    return { action: "done", message: "Your Dreamstime week is used up. It resets on Sunday." };
  }

  if (run.phase === "measure") {
    if (week.left === null) {
      await endRun();
      return { action: "done", message: "Couldn't read your weekly limit on this page. Open Upload > Unfinished and try again." };
    }
    // Fill the whole week with new Vector Studio designs. Files already sitting in Dreamstime's Unfinished section
    // (often your own untitled images) aren't counted: only submitting uses up the week, not uploading.
    const pick = { ...defaults.pick, ...(s.pick || {}) };
    let need = Math.max(0, week.left - (Number(pick.reserve) || 0));
    if (Number(pick.maxPerRun) > 0) need = Math.min(need, Number(pick.maxPerRun));
    await log(`Week: ${week.left} of ${week.limit ?? "?"} left` + (pick.reserve ? `, ${pick.reserve} kept free` : "") +
      ` -> asking Vector Studio for ${need} new designs (files already in Unfinished are left alone).`);
    if (need === 0) {
      run.phase = "submit"; await set({ run });
      return { action: "submit" };
    }
    let r;
    try { r = await link("/dreamstime/fill", { count: need, filters: filtersOf(pick) }); }
    catch (e) { await endRun(); await log(e.message); return { action: "done", message: e.message }; }
    if (r.error && r.job) { r = { started: true, designs: r.job.designs }; }   // already sending: follow that job
    if (!r.started) {
      await log("Vector Studio: " + (r.message || "nothing to send"));
      run.phase = "submit"; await set({ run });
      return { action: "submit" };
    }
    run.phase = "uploading"; run.designs = r.designs; await set({ run });
    const making = r.making ? ` (making ${r.making} new ones first)` : "";
    await log(`Vector Studio is sending ${r.designs} designs${making}.`);
    return { action: "wait", seconds: 600, message: `Vector Studio is sending ${r.designs} designs${making}: JPGs, then vectors, then the CSV.` };
  }

  if (run.phase === "uploading" || run.phase === "waiting") {
    let j;
    try { j = await link("/dreamstime/job"); }
    catch (e) { return { action: "wait", seconds: 120, message: e.message + " (trying again)" }; }
    if (j.step === "making" || j.stage === "making")
      return { action: "wait", seconds: 600, message: `Vector Studio is making ${j.make_total} new designs: ${j.make_step || (j.made || 0) + " done"}...` };
    if (j.stage === "uploading" || j.stage === "starting")
      return { action: "wait", seconds: 600, message: "Vector Studio is uploading (JPGs, then vectors)..." };
    if (j.stage === "waiting_csv") {
      if (run.phase !== "waiting") { run.phase = "waiting"; await set({ run }); }
      return { action: "wait", seconds: 300, message: "Sending the CSV..." };
    }
    if (j.stage === "csv_sent") {
      if (!run.csvAt) { run.csvAt = Date.now(); await set({ run }); await log("CSV sent. Giving Dreamstime a minute to fill the files in."); }
      if (Date.now() - run.csvAt < 75000) return { action: "wait", seconds: 75, message: "CSV sent; Dreamstime is filling in titles and keywords..." };
      run.phase = "submit"; await set({ run });
      return { action: "submit" };
    }
    const msg = (j.messages || []).slice(-1)[0] || j.stage;
    await log("Vector Studio: " + msg);
    run.phase = "submit"; await set({ run });           // submit whatever is ready anyway
    return { action: "submit" };
  }

  if (run.phase === "submit") {
    if (!run.target && week.ready) {
      run.target = (run.submitted || 0) + Math.min(week.ready, week.left ?? week.ready);
      await set({ run });
    }
    if (!week.ready) {
      const waitedCsv = run.csvAt && Date.now() - run.csvAt < 10 * 60000;
      if (waitedCsv) return { action: "wait", seconds: 90, message: "Nothing ready yet; checking again shortly..." };
      await log(`Finished: ${run.submitted} submitted this run; nothing else is ready.`);
      await endRun();
      return { action: "done", message: `Finished: ${run.submitted} submitted. Nothing else is ready to submit.` };
    }
    return { action: "submit" };
  }
  return { action: "idle" };
}

function filtersOf(pick) {
  return { categories: pick.categories, batches: pick.batches, order: pick.order,
    singles: pick.singles !== false, seasonal: pick.seasonal || "any", make: true };
}

async function thumb(f, b) {
  const { code } = await get();
  const vs = await findVS();
  if (!vs.base) return null;
  const r = await fetch(`${vs.base}/thumb?f=${encodeURIComponent(f)}&b=${encodeURIComponent(b)}`, { headers: { "X-VS-Code": code } });
  if (!r.ok) return null;
  const blob = await r.blob();
  return await new Promise((res) => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(blob); });
}

async function submitted(n, message) {
  const s = await get();
  if (!s.run) return;
  s.run.submitted += n;
  await set({ run: s.run });
  await log(`Submitted ${n}. ${message || ""}`.trim());
}

browser.runtime.onMessage.addListener(async (m) => {
  switch (m.type) {
    case "status": {
      const s = await get();
      let vs = null, err = "";
      try { vs = await link("/status"); } catch (e) { err = e.message; }
      return { ...s, vs, vsError: err };
    }
    case "saveSettings": await set(m.settings); return { ok: true };
    case "pair": return pair();
    case "openOptions": await browser.runtime.openOptionsPage(); return { ok: true };
    case "job": try { return await link("/dreamstime/job"); } catch (e) { return { stage: "none", error: e.message }; }
    case "options": try { return await link("/dreamstime/options"); } catch (e) { return { error: e.message }; }
    case "plan": {
      const s = await get();
      const pick = { ...defaults.pick, ...(m.pick || s.pick || {}) };
      try { return await link("/dreamstime/plan", { count: m.count, filters: filtersOf(pick) }); } catch (e) { return { error: e.message }; }
    }
    case "thumb": try { return await thumb(m.f, m.b); } catch (e) { return null; }
    case "start": return startRun(m.mode);
    case "stop": await stopRun(m.reason); return { ok: true };
    case "next": return nextStep(m.week);
    case "submitted": await submitted(m.n, m.message); return { ok: true };
    case "log": await log(m.msg); return { ok: true };
    case "stopWithMessage": await set({ run: null }); await log(m.msg); return { ok: true };
    case "ssState": { const s = await get(); return { ssAuto: s.ssAuto, ssOpen: s.ssOpen }; }
    case "ssPending": try { return await link("/shutterstock/pending" + (m.force ? "?force=1" : "")); } catch (e) { return { error: e.message }; }
    case "ssApplied":
      try { await link("/shutterstock/applied", { id: m.id, ok: m.ok, result: m.result, missing: m.missing }); } catch (e) { /* offline */ }
      await log(`Shutterstock CSV: ${m.result || (m.ok ? "applied" : "not applied")}.`);
      return { ok: true };
    case "ssSkip": try { await link("/shutterstock/skip", { id: m.id }); } catch (e) { /* offline */ } return { ok: true };
  }
});

// Shutterstock: when a queued CSV is due and no Submit page is open, open one in the background; its page script
// applies the CSV. Checked every 5 minutes while Firefox runs.
browser.alarms.get("sscsv").then((a) => { if (!a) browser.alarms.create("sscsv", { periodInMinutes: 5, delayInMinutes: 1 }); });
browser.alarms.onAlarm.addListener(async (a) => {
  if (a.name !== "sscsv") return;
  const s = await get();
  if (!s.ssAuto || !s.ssOpen || !s.code) return;
  let p;
  try { p = await link("/shutterstock/pending"); } catch (e) { return; }
  if (!p || !p.item) return;
  const tabs = await browser.tabs.query({ url: "https://submit.shutterstock.com/portfolio/not_submitted*" });
  if (tabs.length) { await browser.tabs.reload(tabs[0].id); return; }
  await browser.tabs.create({ url: SS_SUBMIT_URL, active: false });
  await log(`Shutterstock: opened the Submit page to apply ${p.item.name}.`);
});

// Weekly: once per Dreamstime week (it resets on Sunday), open the upload page and fill the week.
// The background sleeps between events (Manifest V3), so make the alarm only once.
browser.alarms.get("weekly").then((a) => { if (!a) browser.alarms.create("weekly", { periodInMinutes: 180, delayInMinutes: 2 }); });
browser.alarms.onAlarm.addListener(async (a) => {
  if (a.name !== "weekly") return;
  const s = await get();
  if (!s.autoWeekly || s.run) return;
  const wk = weekKey();
  if (s.lastAutoWeek === wk) return;
  try { await link("/status"); } catch (e) { return; }     // only when Vector Studio is open
  await set({ lastAutoWeek: wk });
  await log("New Dreamstime week: filling it automatically.");
  await startRun("fill", true);
});
