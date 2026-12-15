/* Vector Studio for Dreamstime: runs in Dreamstime's Upload section (the upload frame).
   Reads the week from the page itself (limit_images = weekly maximum, real_image_limit = left this week,
   uO.numberReadySubmit = files ready to submit, uO.unfinishedFilesNr = unfinished files) and presses
   Dreamstime's own "Submit completed" button and its Confirm, exactly as you would. Never types a captcha:
   when Dreamstime asks for the human check it waits for you. */
(() => {
  if (window.__vsDreamstime) return;
  window.__vsDreamstime = true;

  const W = window.wrappedJSObject || window;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const send = (m) => browser.runtime.sendMessage(m);
  let panel, lines, btns, stopped = false;

  function par() { try { return W.parent; } catch (e) { return null; } }
  function uO() { try { return (par() && par().uO) || W.uO || null; } catch (e) { return null; } }
  function num(v) { if (v === undefined || v === null || v === "") return null; const n = Number(v); return Number.isFinite(n) ? n : null; }
  function pageVar(name) {
    for (const w of [W, par()]) {
      try { const v = num(w && w[name]); if (v !== null) return v; } catch (e) { /* other origin */ }
    }
    return null;
  }
  function isUploadFrame() {
    return !!document.getElementById("js-copyInfo-btn-submit") || !!document.getElementById("js-mainloader") ||
      typeof W.submitCompleted === "function";
  }
  async function waitFor(fn, ms, step = 250) {
    const end = Date.now() + ms;
    while (Date.now() < end) { const v = fn(); if (v) return v; await sleep(step); }
    return null;
  }
  const visible = (el) => !!el && el.offsetParent !== null && el.dataset.state !== "hidden";
  const plain = (h) => (new DOMParser().parseFromString(String(h || ""), "text/html").body.textContent || "").trim();
  const captchaOpen = () => { try { return !!(W.uploadCaptchaOpen || (par() && par().uploadCaptchaOpen)); } catch (e) { return false; } };

  // ---------------------------------------------------------------- panel
  function buildPanel() {
    panel = document.createElement("div");
    panel.id = "vsdt-panel";
    const head = document.createElement("div");
    head.className = "vsdt-head";
    head.textContent = "Vector Studio | Dreamstime";
    const min = document.createElement("button");
    min.className = "vsdt-min"; min.textContent = "-"; min.title = "Minimize";
    min.onclick = () => panel.classList.toggle("vsdt-small");
    head.appendChild(min);
    lines = document.createElement("div");
    lines.className = "vsdt-lines";
    btns = document.createElement("div");
    btns.className = "vsdt-btns";
    const mk = (t, cls, fn) => { const b = document.createElement("button"); b.textContent = t; b.className = cls; b.onclick = fn; btns.appendChild(b); return b; };
    mk("Fill my week", "vsdt-go", async () => { const r = await send({ type: "start", mode: "fill" }); if (r && !r.ok) say(r.error); });
    mk("Submit ready now", "", async () => { const r = await send({ type: "start", mode: "submit" }); if (r && !r.ok) say(r.error); });
    mk("Stop", "vsdt-stop", async () => { stopped = true; await send({ type: "stop" }); say("Stopped."); });
    const prog = document.createElement("div");
    prog.className = "vsp-box";
    const choose = document.createElement("a");
    choose.className = "vsdt-choose"; choose.href = "#"; choose.textContent = "Choose what to upload";
    choose.onclick = (e) => { e.preventDefault(); send({ type: "openOptions" }); };
    panel.append(head, prog, lines, btns, choose);
    document.documentElement.appendChild(panel);
  }
  function say(text, cls = "") {
    if (!lines) return;
    const p = document.createElement("div");
    p.className = "vsdt-line " + cls;
    p.textContent = text;
    lines.appendChild(p);
    while (lines.childNodes.length > 7) lines.removeChild(lines.firstChild);
  }
  function showWeek(w) {
    let el = panel.querySelector(".vsdt-week");
    if (!el) { el = document.createElement("div"); el.className = "vsdt-week"; panel.insertBefore(el, panel.querySelector(".vsp-box")); }
    const left = w.left === null ? "?" : w.left, lim = w.limit === null ? "?" : w.limit;
    el.textContent = `This week: ${left} of ${lim} left | ${w.ready ?? "?"} ready | ${w.unfinished ?? "?"} unfinished`;
  }

  // ---------------------------------------------------------------- reading the page
  async function openUnfinished() {
    const u = uO();
    if (u && u.unfinishedTab === "js-upload" && document.getElementById("unfinished")) return;
    const tab = document.getElementById("js-upload-anchor");
    if (tab) tab.click();
    else { try { W.loadPages("js-upload"); } catch (e) { /* not on the upload page */ } }
    await waitFor(() => document.getElementById("unfinished"), 20000);
    await sleep(1500);
  }

  async function readWeek() {
    try { W.ajaxNumberReadySubmit(); } catch (e) { /* the page counts on its own */ }
    await sleep(800);
    await waitFor(() => { try { return !W.readySubmitPending; } catch (e) { return true; } }, 15000);
    const u = uO() || {};
    let limit = pageVar("limit_images"), left = pageVar("real_image_limit");
    if (limit === null) {     // fall back to the page's own wording
      const m = (document.body.innerText || "").match(/(?:submit up to|can upload|only make)\s+([\d,]+)\s+(?:uploads|images|files|submissions)\s+per week/i);
      if (m) limit = Number(m[1].replace(/,/g, ""));
    }
    return { limit, left, ready: num(u.numberReadySubmit), unfinished: num(u.unfinishedFilesNr), captcha: captchaOpen() };
  }

  // ---------------------------------------------------------------- submitting
  async function submitOnce(week) {
    const btn = document.getElementById("js-copyInfo-btn-submit");
    const u = uO();
    if (u) u.actionMessages = "";
    say(`Pressing "Submit completed" (${week.ready} ready)...`);
    if (visible(btn)) btn.click();
    else { try { W.submitCompleted(); } catch (e) { return { error: "Dreamstime's Submit button isn't on this page." }; } }
    const pop = await waitFor(() => document.querySelector(".popup-confirm__description"), 10000);
    const popText = pop ? pop.textContent.trim() : "";
    if (/massive uploads|weekly upload limit/i.test(popText)) {
      const c = document.querySelector(".js-confirm-cancel"); if (c) c.click();
      return { full: true, message: popText };
    }
    const ok = await waitFor(() => document.querySelector(".js-confirm"), 5000);
    if (!ok) return { error: "Dreamstime's confirm window didn't open." };
    await sleep(600 + Math.random() * 900);         // a person's pause before Confirm
    ok.click();
    say("Confirmed. Waiting for Dreamstime...");
    const res = await waitFor(() => {
      if (captchaOpen()) return "captcha";
      const m = uO() && uO().actionMessages;
      return m && !/please wait/i.test(m) ? m : null;
    }, 90000, 500);
    if (res === "captcha") return { captcha: true };
    const msg = plain(res || "");
    if (!msg) return { error: "No answer from Dreamstime yet; it may still be submitting." };
    if (/^Submission stopped:/i.test(msg)) return { stoppedBySite: true, message: msg };
    if (/No files were submitted/i.test(msg)) return { n: 0, message: msg };
    const m = msg.match(/(\d+)\s+(?:files?|images?|media)/i);
    const n = m ? Number(m[1]) : Math.min(week.ready || 0, week.left ?? 100, 100);
    return { n, message: msg };
  }

  // ---------------------------------------------------------------- one step per page load
  async function waitCaptcha() {
    say("Dreamstime wants a human check. Please solve it; I'll carry on afterwards.", "vsdt-warn");
    await waitFor(() => !captchaOpen(), 30 * 60000, 2000);
  }

  async function showProgress() {
    const st = await send({ type: "status" }).catch(() => null);
    const job = st && st.run && st.run.mode === "fill" && st.run.phase !== "measure" ? await send({ type: "job" }).catch(() => null) : null;
    if (panel) VSProgress.render(panel.querySelector(".vsp-box"), st && st.run, job);
    return { st, job };
  }

  // Waits, keeping the progress bar live; ends early when Vector Studio moves to the next stage.
  async function countdown(seconds, message) {
    say(message);
    const end = Date.now() + seconds * 1000;
    let first = null;
    while (Date.now() < end) {
      if (stopped) return false;
      const { st, job } = await showProgress();
      if (st && !st.run) return false;          // stopped from the popup
      const stage = job ? job.stage : null;
      if (first === null) first = stage;
      else if (stage !== first && ["waiting_csv", "csv_sent", "error", "stopped"].includes(stage)) return true;
      await sleep(3000);
    }
    return true;
  }

  async function step() {
    showProgress();
    await openUnfinished();
    const week = await readWeek();
    showWeek(week);
    if (week.captcha) await waitCaptcha();
    const next = await send({ type: "next", week });
    if (!next || next.action === "idle") return;
    if (next.action === "done") { say(next.message || "Done.", "vsdt-ok"); return; }
    if (next.action === "captcha") { await waitCaptcha(); return reload(2); }
    if (next.action === "wait") {
      if (await countdown(next.seconds, next.message)) reload(0);
      return;
    }
    if (next.action === "submit") {
      showProgress();
      if (!week.ready) return reload(5);
      const r = await submitOnce(week);
      if (r.captcha) { await waitCaptcha(); return reload(3); }
      if (r.full) { await send({ type: "stopWithMessage", msg: "Week is full: " + r.message }); say("Week is full.", "vsdt-ok"); return; }
      if (r.stoppedBySite) { await send({ type: "stopWithMessage", msg: r.message }); say(r.message, "vsdt-warn"); return; }
      if (r.error) { say(r.error + " Trying again in a minute.", "vsdt-warn"); await send({ type: "log", msg: r.error }); return reload(60); }
      await send({ type: "submitted", n: r.n, message: r.message });
      say(r.message, "vsdt-ok");
      showProgress();
      return reload(8);       // fresh numbers for the next round
    }
  }

  function reload(seconds) {
    setTimeout(() => { if (!stopped) { try { W.top.location.reload(); } catch (e) { location.reload(); } } }, seconds * 1000);
  }

  // ---------------------------------------------------------------- start
  (async () => {
    const found = await waitFor(isUploadFrame, 25000, 500);
    if (!found) return;
    buildPanel();
    const st = await send({ type: "status" }).catch(() => null);
    if (st && st.vsError) say(st.vsError, "vsdt-warn");
    else if (st && st.vs) say(`Vector Studio ${st.vs.version}: ${st.vs.unsent} unsent Dreamstime designs` +
      (st.vs.dreamstime_login ? "." : " (add your Dreamstime FTP login in Vector Studio)."));
    if (st && st.run) { say(st.run.mode === "fill" ? "Filling your week..." : "Submitting ready files..."); await step(); }
    else { await openUnfinished(); const w = await readWeek(); showWeek(w); send({ type: "next", week: w }); }
  })();
})();
