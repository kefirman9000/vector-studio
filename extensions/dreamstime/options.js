const $ = (id) => document.getElementById(id);
const send = (m) => browser.runtime.sendMessage(m);
let pick = {};

function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  Object.assign(e, props);
  kids.forEach((k) => e.append(k));
  return e;
}

function checklist(box, items, chosen) {
  while (box.firstChild) box.removeChild(box.firstChild);
  items.forEach((it) => {
    const cb = el("input", { type: "checkbox", value: it.name, checked: !chosen || chosen.includes(it.name) });
    box.append(el("label", {}, cb, it.label || it.name, el("span", { className: "count", textContent: it.unsent + " unsent" })));
  });
}

function chosen(box) {
  const all = [...box.querySelectorAll("input")];
  const on = all.filter((c) => c.checked).map((c) => c.value);
  return on.length === all.length ? null : on;     // null = all, now and later
}

function readForm() {
  return {
    categories: chosen($("cats")),
    batches: chosen($("batches")),
    order: (document.querySelector("input[name=order]:checked") || {}).value || "newest",
    singles: $("singles").checked,
    make: $("make").checked,
    seasonal: $("seasonal").value,
    maxPerRun: Math.max(0, parseInt($("maxPerRun").value, 10) || 0),
    reserve: Math.max(0, parseInt($("reserve").value, 10) || 0)
  };
}

async function load() {
  const s = await send({ type: "status" });
  pick = { categories: null, batches: null, order: "newest", singles: true, seasonal: "any", maxPerRun: 0, reserve: 0, make: true, ...(s.pick || {}) };
  const o = await send({ type: "options" });
  if (!o || o.error) {
    $("summary").className = "warn";
    $("summary").textContent = (o && o.error) || "Vector Studio isn't reachable. Open it and check the pairing code in the popup.";
    return;
  }
  checklist($("cats"), o.categories, pick.categories);
  checklist($("batches"), o.batches.map((b) => ({ ...b, label: b.name + " (" + new Date(b.made * 1000).toLocaleDateString() + ")" })), pick.batches);
  (document.querySelector(`input[name=order][value=${pick.order}]`) || {}).checked = true;
  $("singles").checked = pick.singles !== false;
  $("make").checked = pick.make !== false;
  $("seasonal").value = pick.seasonal || "any";
  $("maxPerRun").value = pick.maxPerRun || 0;
  $("reserve").value = pick.reserve || 0;
  $("nsingles").textContent = o.singles + " unsent";
  $("nseasonal").textContent = o.seasonal + " unsent";
  $("pvhint").textContent = `${o.total} unsent Dreamstime designs in Vector Studio.`;
  preview();
}

async function preview() {
  const p = readForm();
  const s = await send({ type: "status" });
  const w = s.week;
  let count = 24;
  let why = "first 24 (open Dreamstime's Upload page once so it knows your week)";
  if (w && w.left !== null && w.left !== undefined) {
    count = Math.max(0, w.left - Math.max(w.ready || 0, w.unfinished || 0) - p.reserve);
    why = `what's left of your week: ${w.left} left - ${Math.max(w.ready || 0, w.unfinished || 0)} already waiting` + (p.reserve ? ` - ${p.reserve} kept free` : "");
  }
  if (p.maxPerRun > 0) { count = Math.min(count, p.maxPerRun); why += `, at most ${p.maxPerRun}`; }
  const r = await send({ type: "plan", pick: p, count });
  const grid = $("grid");
  while (grid.firstChild) grid.removeChild(grid.firstChild);
  if (!r || r.error) { $("summary").textContent = (r && r.error) || "No answer from Vector Studio."; return; }
  if (r.fresh) {
    $("summary").className = "";
    $("summary").textContent = `Fill my week makes a fresh batch of ${count} random vectors (${why})` +
      (p.categories ? `, from the ${p.categories.length} categories ticked here` : ", from every category") +
      ", then uploads and submits them. (Change this in Vector Studio > Upload > Dreamstime.)";
    return;
  }
  const fresh = r.designs.filter((d) => !d.eps_only);
  const extra = r.designs.length - fresh.length;
  $("summary").className = "";
  $("summary").textContent = `${fresh.length} designs would go (${why}); ${r.matching} match your choices.` +
    (extra ? ` Plus ${extra} vector file(s) whose JPG went earlier.` : "");
  for (const d of fresh) {
    const img = el("img", { alt: "" });
    grid.append(el("div", { className: "tile" }, img,
      el("div", {}, el("div", { textContent: d.title }), el("div", { className: "cat", textContent: d.category + (d.season ? " | " + d.season : "") }))));
    send({ type: "thumb", f: d.batch, b: d.base }).then((url) => { if (url) img.src = url; });
  }
}

document.querySelectorAll("[data-all]").forEach((b) => b.onclick = () => { $(b.dataset.all).querySelectorAll("input").forEach((c) => c.checked = true); preview(); });
document.querySelectorAll("[data-none]").forEach((b) => b.onclick = () => { $(b.dataset.none).querySelectorAll("input").forEach((c) => c.checked = false); preview(); });
document.addEventListener("change", () => { $("saved").textContent = ""; preview(); });
$("preview").onclick = preview;
$("save").onclick = async () => {
  pick = readForm();
  await send({ type: "saveSettings", settings: { pick } });
  $("saved").textContent = "Saved. The next Fill my week uses these.";
};
load();
