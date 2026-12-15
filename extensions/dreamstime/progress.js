/* Shared by the on-page panel and the popup: the 5 steps of a run and a progress bar for the current one. */
(function (root) {
  const STEPS = ["JPGs", "Dreamstime takes them in", "Vectors (EPS)", "CSV", "Submit"];

  function where(run, job) {
    // -> {step 0-4, done 0-1 or null (busy), text}
    if (!run) return null;
    if (run.phase === "submit") {
      const target = Math.max(run.target || 0, run.submitted || 0);
      return { step: 4, done: target ? Math.min(1, (run.submitted || 0) / target) : null,
        text: `Submitted ${run.submitted || 0}${target ? " of " + target : ""}` };
    }
    if (run.phase === "measure") return { step: 0, done: null, text: "Reading your week..." };
    if (!job || job.stage === "none" || job.stage === "starting") return { step: 0, done: null, text: "Starting..." };
    if (job.step === "making" || job.stage === "making")
      return { step: 0, done: job.make_total ? (job.made || 0) / job.make_total : null,
        text: `Making ${job.make_total} new designs: ${job.make_step || (job.made || 0) + " done"}` };
    if (job.stage === "uploading") {
      if (job.step === "intake") {
        const t = job.jpg_total || 0, left = job.intake_left ?? t;
        return { step: 1, done: t ? (t - left) / t : null, text: `Dreamstime has taken in ${t - left} of ${t} JPGs` };
      }
      if (job.step === "vectors")
        return { step: 2, done: job.eps_total ? job.eps_done / job.eps_total : null, text: `Vector ${job.eps_done} of ${job.eps_total}` };
      return { step: 0, done: job.jpg_total ? job.jpg_done / job.jpg_total : null,
        text: `JPG ${job.jpg_done} of ${job.jpg_total}` + (job.current ? " - " + job.current : "") };
    }
    if (job.stage === "waiting_csv") return { step: 3, done: null, text: "Sending the CSV..." };
    if (job.stage === "csv_sent") return { step: 3, done: 1, text: "CSV sent; Dreamstime is filling in the details" };
    if (job.stage === "error") return { step: 0, done: null, text: "Problem: " + ((job.messages || []).slice(-1)[0] || "see log"), bad: true };
    return { step: 0, done: null, text: job.stage };
  }

  function render(box, run, job) {
    while (box.firstChild) box.removeChild(box.firstChild);
    const w = where(run, job);
    if (!w) { box.style.display = "none"; return; }
    box.style.display = "block";
    const steps = document.createElement("div");
    steps.className = "vsp-steps";
    STEPS.forEach((name, i) => {
      if (run.mode === "submit" && i < 4) return;
      const s = document.createElement("span");
      s.className = "vsp-step " + (i < w.step ? "vsp-done" : i === w.step ? "vsp-now" : "");
      s.textContent = (i < w.step ? "✓ " : (i + 1) + ". ") + name;
      steps.appendChild(s);
    });
    const bar = document.createElement("div");
    bar.className = "vsp-bar" + (w.done === null ? " vsp-busy" : "");
    const fill = document.createElement("div");
    fill.className = "vsp-fill";
    fill.style.width = w.done === null ? "35%" : Math.round(w.done * 100) + "%";
    bar.appendChild(fill);
    const text = document.createElement("div");
    text.className = "vsp-text" + (w.bad ? " vsp-bad" : "");
    text.textContent = w.text + (w.done !== null && w.done !== undefined ? `  (${Math.round(w.done * 100)}%)` : "");
    box.append(steps, bar, text);
  }

  root.VSProgress = { render, where };
})(typeof window !== "undefined" ? window : this);
