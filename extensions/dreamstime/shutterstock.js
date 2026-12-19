/* Vector Studio for Dreamstime & Shutterstock: Shutterstock's Submit page.

   After Vector Studio has sent designs to Shutterstock (FTPS), it queues the CSV with just those designs. On
   submit.shutterstock.com/portfolio/not_submitted/... this script asks (through the background) for a CSV that is
   due - the files have had about 5 minutes to show up - then presses Shutterstock's own "Upload CSV" button, gives
   the dialog the CSV and presses its upload button once, as Shutterstock's help asks. It reads the result
   ("CSV processing complete", "N of M rows processed successfully") and reports back; files that weren't there yet
   are tried again 10 minutes later. Nothing is ever submitted for review: that stays your click. */
(() => {
  if (window.top !== window || window.__vsShutterstock) return;
  window.__vsShutterstock = true;
  const send = (m) => browser.runtime.sendMessage(m);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const text = (el) => (el && (el.innerText || el.textContent) || "").replace(/\s+/g, " ").trim();
  let busy = false;

  // ---- a small status panel (same look as on Dreamstime)
  let panel = null, lines = null;
  function ui() {
    if (panel) return;
    panel = document.createElement("div");
    panel.id = "vsdt-panel";
    panel.innerHTML = '<div class="vsdt-head"><span>Vector Studio \u00b7 Shutterstock CSV</span>' +
      '<button class="vsdt-min" title="Smaller">\u2013</button></div><div class="vsdt-week"></div><div class="vsdt-lines"></div>' +
      '<div class="vsdt-btns"><button class="vsdt-go" data-a="now">Apply CSV now</button><button data-a="skip">Skip this CSV</button></div>';
    document.body.appendChild(panel);
    lines = panel.querySelector(".vsdt-lines");
    panel.querySelector(".vsdt-min").onclick = () => panel.classList.toggle("vsdt-small");
    panel.querySelector('[data-a="now"]').onclick = () => run(true);
    panel.querySelector('[data-a="skip"]').onclick = async () => {
      const p = await send({ type: "ssPending" });
      if (p && p.item) { await send({ type: "ssSkip", id: p.item.id }); say("Skipped " + p.item.name + ".", "ok"); }
      tick();
    };
  }
  function head(t) { ui(); panel.querySelector(".vsdt-week").textContent = t; }
  function say(t, cls) {
    ui();
    const d = document.createElement("div");
    d.className = "vsdt-line" + (cls ? " vsdt-" + cls : "");
    d.textContent = new Date().toLocaleTimeString() + "  " + t;
    lines.appendChild(d);
    lines.scrollTop = 1e6;
    send({ type: "log", msg: "Shutterstock: " + t }).catch(() => {});
  }

  // ---- finding Shutterstock's controls (data-testid first, then the visible words, so a redesign is less likely to break it)
  function csvButton() {
    return document.querySelector('[data-testid="csv-upload"]') ||
      [...document.querySelectorAll("button, [role=button]")].find((b) => /^(upload )?csv$/i.test(text(b)));
  }
  function dialogs() { return [...document.querySelectorAll('[role="dialog"], .MuiDialog-root, .MuiModal-root')]; }
  function fileInput() {
    const ins = [...document.querySelectorAll('input[type="file"]')];
    return ins.find((i) => /csv/i.test(i.accept || "")) || ins.find((i) => dialogs().some((d) => d.contains(i))) || null;
  }
  async function waitFor(fn, ms, step = 300) {
    const end = Date.now() + ms;
    while (Date.now() < end) { const v = fn(); if (v) return v; await sleep(step); }
    return null;
  }

  async function apply(p) {
    const name = p.item.name;
    const file = new File([p.csv], name, { type: "text/csv" });
    let input = fileInput();
    if (!input) {
      const b = csvButton();
      if (!b) { say("Couldn't find Shutterstock's 'Upload CSV' button on this page.", "warn"); return { ok: false, result: "no CSV button" }; }
      b.click();
      input = await waitFor(fileInput, 8000);
    }
    if (!input) {
      // the dialog may first need its own "Upload" / "Choose file" button pressed to create the file field
      const d = dialogs().pop();
      const pick = d && [...d.querySelectorAll("button")].find((x) => /upload|choose|select|browse/i.test(text(x)));
      if (pick) { pick.click(); input = await waitFor(fileInput, 5000); }
    }
    if (!input) { say("Opened the CSV dialog but found no file field in it.", "warn"); return { ok: false, result: "no file field" }; }
    const dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
    say(`Gave Shutterstock ${name} (${p.item.count} designs).`);
    // some versions show the chosen file and wait for an Upload click: press it once
    await sleep(1200);
    const d = dialogs().pop();
    const up = d && [...d.querySelectorAll("button")].find((x) => /^(upload|submit|upload csv|continue)$/i.test(text(x)) && !x.disabled);
    if (up && !/processing/i.test(text(document.body))) up.click();
    // wait for "is processing" and then "CSV processing complete"
    const done = await waitFor(() => {
      const t = text(document.body);
      if (/CSV processing complete/i.test(t) || /rows processed successfully/i.test(t)) return t;
      return null;
    }, 6 * 60000, 1500);
    if (!done) {
      const t = text(document.body);
      if (/is processing/i.test(t)) { say("Shutterstock is still processing the CSV; it will finish on its own.", "ok"); return { ok: true, result: "processing" }; }
      say("No answer from Shutterstock about the CSV yet; it will be tried again later.", "warn");
      return { ok: false, result: "no answer", missing: 1 };
    }
    const m = done.match(/(\d+)\s+of\s+(\d+)\s+rows processed successfully/i);
    const okN = m ? +m[1] : p.item.count, total = m ? +m[2] : p.item.count;
    const notFound = (done.match(/We didn't find this file/gi) || []).length;
    const missing = m ? total - okN : notFound;
    const closeBtn = dialogs().map((dd) => [...dd.querySelectorAll("button")].find((x) => /close|ok|done|got it/i.test(text(x)) ||
      x.getAttribute("aria-label") === "close")).find(Boolean);
    if (missing) {
      say(`CSV applied to ${okN} of ${total} designs; ${missing} ${missing === 1 ? "wasn't" : "weren't"} on the page yet ` +
        "(tried again in 10 minutes).", "warn");
    } else {
      say(`CSV applied to all ${total} designs. Check them and press Submit when you're happy.`, "ok");
      if (closeBtn) closeBtn.click();
    }
    return { ok: true, result: `${okN} of ${total}`, missing };
  }

  async function run(force) {
    if (busy) return;
    busy = true;
    try {
      const st = await send({ type: "ssState" });
      if (!st.ssAuto && !force) { head("Automatic CSV is off (extension options)."); return; }
      const p = await send({ type: "ssPending", force });
      if (!p || p.error) { head(p && p.error ? p.error : "Vector Studio isn't connected."); return; }
      if (!p.item) {
        head(p.queued ? `${p.queued} CSV waiting: the files get a few minutes to appear` +
          (p.next_in ? ` (next in about ${Math.max(1, Math.round(p.next_in / 60))} min)` : "") : "No Shutterstock CSV waiting.");
        return;
      }
      if (!csvButton() && !fileInput()) {
        head("Open the Submit page (Portfolio \u203a Not submitted \u203a Images) to apply the CSV.");
        return;
      }
      head(`Applying ${p.item.name} (${p.item.count} designs)...`);
      const r = await apply(p);
      await send({ type: "ssApplied", id: p.item.id, ok: r.ok, result: r.result, missing: r.missing || 0 });
      head(r.ok && !r.missing ? "Done. Submitting for review is up to you." : "Waiting to try again.");
      if (r.ok) setTimeout(() => location.reload(), 4000);      // show the new titles and keywords
    } catch (e) {
      say("Error: " + e.message, "warn");
    } finally {
      busy = false;
    }
  }
  function tick() { run(false); }
  if (/^\/portfolio\/not_submitted/.test(location.pathname) || csvButton()) {
    setTimeout(tick, 4000);
    setInterval(tick, 60000);
  }
})();
