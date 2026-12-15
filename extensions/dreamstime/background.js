/* Vector Studio for Dreamstime: background.
   Talks to Vector Studio's local link (127.0.0.1:47823, pairing code) and keeps the run's state, so the upload
   page can reload between steps and carry on.

   A run ("Fill my week"):
     1. the upload page reports the week: limit, left, ready-to-submit, unfinished
     2. Vector Studio is asked to send (left - ready - unfinished) unsent designs by FTP, then the CSV
     3. the page reloads every 2 minutes until Vector Studio says the CSV went in (+ a minute for Dreamstime to apply it)
     4. the page presses Dreamstime's own "Submit completed" + Confirm, reloads, and repeats until the week is used
   "Submit ready now" starts at step 4. */

const LINK = "http://127.0.0.1:47823";
const UPLOAD_URL = "https://www.dreamstime.com/upload";

const defaults = {
  code: "",
  autoWeekly: false,
  run: null,            // {mode: "fill"|"submit", phase, startedAt, submitted, designs, csvAt, target}
  // what to upload (the options page): categories/batches null = all
  pick: { categories: null, batches: null, order: "newest", singles: true, seasonal: "any", maxPerRun: 0, reserve: 0 },
  week: null,           // last numbers read on the page {limit, left, ready, unfinished, at}
  log: [],
  lastAutoWeek: ""
};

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
}

async function link(path, body) {
  const { code } = await get();
  if (!code) throw new Error("Enter Vector Studio's pairing code (Upload tab) in this extension's popup.");
  let r;
  try {
    r = await fetch(LINK + path, {
      method: body === undefined ? "GET" : "POST",
      headers: { "X-VS-Code": code, "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store"
    });
  } catch (e) {
    throw new Error("Vector Studio isn't reachable. It needs Vector Studio 1.79 or newer running on this computer: " +
      "its Upload tab shows a 'Dreamstime browser extension - pairing code' line at the bottom. No line there means " +
      "an older Vector Studio; update it.");
  }
  const j = await r.json().catch(() => ({}));
  if (!r.ok && r.status !== 409) throw new Error(j.error || ("Vector Studio said " + r.status));
  return j;
}

// Dreamstime's week starts on Sunday.
function weekKey(d = new Date()) {
  const s = new Date(d); s.setHours(0, 0, 0, 0); s.setDate(s.getDate() - s.getDay());
  return s.toISOString().slice(0, 10);
}

async function startRun(mode) {
  const s = await get();
  if (s.run) return { ok: false, error: "A run is already going. Stop it first." };
  await set({ run: { mode, phase: mode === "fill" ? "measure" : "submit", startedAt: Date.now(), submitted: 0, designs: 0 } });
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
async function nextStep(week) {
  let s = await get();
  await set({ week: { ...week, at: Date.now() } });
  link("/dreamstime/report", { limit: week.limit, left: week.left, ready: week.ready }).catch(() => {});
  const run = s.run;
  if (!run) return { action: "idle" };
  if (week.captcha) return { action: "captcha" };
  if (week.left !== null && week.left <= 0) {
    await log(`Week is full (${week.limit ?? "?"} per week). Done.`);
    await set({ run: null });
    return { action: "done", message: "Your Dreamstime week is used up. It resets on Sunday." };
  }

  if (run.phase === "measure") {
    if (week.left === null) {
      await set({ run: null });
      return { action: "done", message: "Couldn't read your weekly limit on this page. Open Upload > Unfinished and try again." };
    }
    // unfinished files (ready ones included) already wait on Dreamstime, so only the rest of the week is uploaded
    const waiting = Math.max(week.ready || 0, week.unfinished || 0);
    const pick = { ...defaults.pick, ...(s.pick || {}) };
    let need = Math.max(0, week.left - waiting - (Number(pick.reserve) || 0));
    if (Number(pick.maxPerRun) > 0) need = Math.min(need, Number(pick.maxPerRun));
    await log(`Week: ${week.left} of ${week.limit ?? "?"} left, ${week.ready || 0} ready, ${week.unfinished || 0} unfinished` +
      (pick.reserve ? `, ${pick.reserve} kept free` : "") + ` -> asking Vector Studio for ${need}.`);
    if (need === 0) {
      run.phase = "submit"; await set({ run });
      return { action: "submit" };
    }
    let r;
    try { r = await link("/dreamstime/fill", { count: need, filters: filtersOf(pick) }); }
    catch (e) { await set({ run: null }); await log(e.message); return { action: "done", message: e.message }; }
    if (r.error && r.job) { r = { started: true, designs: r.job.designs }; }   // already sending: follow that job
    if (!r.started) {
      await log("Vector Studio: " + (r.message || "nothing to send"));
      run.phase = "submit"; await set({ run });
      return { action: "submit" };
    }
    run.phase = "uploading"; run.designs = r.designs; await set({ run });
    await log(`Vector Studio is sending ${r.designs} designs.`);
    return { action: "wait", seconds: 600, message: `Vector Studio is sending ${r.designs} designs: JPGs, then vectors, then the CSV.` };
  }

  if (run.phase === "uploading" || run.phase === "waiting") {
    let j;
    try { j = await link("/dreamstime/job"); }
    catch (e) { return { action: "wait", seconds: 120, message: e.message + " (trying again)" }; }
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
      await set({ run: null });
      return { action: "done", message: `Finished: ${run.submitted} submitted. Nothing else is ready to submit.` };
    }
    return { action: "submit" };
  }
  return { action: "idle" };
}

function filtersOf(pick) {
  return { categories: pick.categories, batches: pick.batches, order: pick.order,
    singles: pick.singles !== false, seasonal: pick.seasonal || "any" };
}

async function thumb(f, b) {
  const { code } = await get();
  const r = await fetch(`${LINK}/thumb?f=${encodeURIComponent(f)}&b=${encodeURIComponent(b)}`, { headers: { "X-VS-Code": code } });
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
  }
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
  await startRun("fill");
});
