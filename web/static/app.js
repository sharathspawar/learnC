// learnC local IDE — page logic (scaffold). Sends the editor text to POST /build and draws the result.
// The response shape is defined in web/build.py. All text is inserted with textContent (no HTML injection).
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const code = $("code"), gutter = $("gutter"), status = $("status");
  const token = new URLSearchParams(location.hash.slice(1)).get("token") || "";
  const STAGES = ["preprocess", "compile", "assemble", "link", "run"];
  let timer = null, seq = 0;

  // One colour per C line (golden-angle hues so neighbours differ).
  const colour = (n, a = 0.22) => `hsla(${(n * 137.5) % 360}, 70%, 55%, ${a})`;

  function el(tag, text, cls) { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; }
  function setStatus(text, kind = "") { status.textContent = text; status.className = kind; }

  // ---- editor: line-number gutter ----
  function drawGutter(colouredLines = new Set()) {
    const n = code.value.split("\n").length;
    gutter.replaceChildren(...Array.from({ length: n }, (_, i) => {
      const s = el("span", String(i + 1));
      s.dataset.line = i + 1;
      if (colouredLines.has(i + 1)) s.style.background = colour(i + 1);
      return s;
    }));
    code.style.height = "auto"; code.style.height = code.scrollHeight + "px";
  }
  function lightLine(n) {
    gutter.querySelectorAll("span.lit").forEach((s) => s.classList.remove("lit"));
    document.querySelectorAll("#asm tr.lit").forEach((r) => r.classList.remove("lit"));
    if (n == null) return;
    gutter.querySelector(`span[data-line="${n}"]`)?.classList.add("lit");
    document.querySelectorAll(`#asm tr[data-cline="${n}"]`).forEach((r) => r.classList.add("lit"));
  }
  gutter.addEventListener("mouseover", (e) => lightLine(e.target.dataset?.line ?? null));
  gutter.addEventListener("mouseleave", () => lightLine(null));

  // ---- tabs ----
  document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((x) => x.setAttribute("aria-selected", String(x === b)));
    document.querySelectorAll(".panel").forEach((p) => { p.hidden = p.id !== "panel-" + b.dataset.panel; });
  }));

  // ---- pipeline strip ----
  function markStages(stages) {
    STAGES.forEach((name) => {
      const li = document.querySelector(`#pipeline li[data-stage="${name}"]`);
      li.classList.remove("ok", "bad", "busy");
      if (stages === "busy") li.classList.add("busy");
      else if (stages && stages[name]) li.classList.add(stages[name].ok ? "ok" : "bad");
    });
  }

  // ---- render one build result ----
  function render(res) {
    const s = res.stages || {};
    markStages(s);
    const errs = STAGES.map((n) => s[n] && s[n].stderr ? `[${n}] ${s[n].stderr.trim()}` : "").filter(Boolean);
    $("stderr").hidden = errs.length === 0; $("stderr").textContent = errs.join("\n\n");

    const pp = s.preprocess || {};
    $("pp-stat").textContent = pp.ok ? `${pp.lines_in} lines you wrote → ${pp.lines_out} lines the compiler sees (+${pp.lines_out - pp.lines_in} pasted in by #include)` : "";
    // Split at the last line marker that points back to the learner's file (not /usr/... or <built-in>).
    const lines = (pp.text || "").split("\n");
    let cut = 0;
    lines.forEach((l, i) => { const m = /^# \d+ "([^"]+)"/.exec(l); if (m && !m[1].startsWith("/usr/") && !m[1].startsWith("<")) cut = i; });
    $("pp-head").textContent = lines.slice(0, cut).join("\n");
    $("pp-headers-sum").textContent = "Show what #include pasted in (click to open)";
    $("pp-headers").hidden = cut === 0;
    $("pp-text").textContent = lines.slice(cut).join("\n");

    const asm = $("asm"); asm.replaceChildren();
    const used = new Set();
    (s.compile?.asm || []).forEach((row) => {
      const tr = el("tr"); if (row.cline != null) { tr.dataset.cline = row.cline; tr.style.background = colour(row.cline); used.add(row.cline); }
      if (/^[\w.$]+:\s*$/.test(row.text)) tr.classList.add("label");
      tr.append(el("td", row.cline ?? "", "cl"), el("td", row.text));
      tr.addEventListener("mouseenter", () => lightLine(row.cline)); tr.addEventListener("mouseleave", () => lightLine(null));
      asm.append(tr);
    });
    drawGutter(used);

    const tb = $("bytes").tBodies[0]; tb.replaceChildren();
    (s.assemble?.bytes || []).forEach((b) => { const tr = el("tr"); tr.append(el("td", b.addr), el("td", b.hex), el("td", b.asm)); tb.append(tr); });

    const sec = s.link?.sections || {}, box = $("sections"); box.replaceChildren();
    const max = Math.max(1, ...["text", "data", "bss"].map((k) => sec[k] || 0));
    [["text", "#1971c2"], ["data", "#2b8a3e"], ["bss", "#e67700"]].forEach(([k, c]) => {
      const row = el("div", null, "bar"), fill = el("span", null, "fill");
      fill.style.width = `${(60 * (sec[k] || 0)) / max}%`; fill.style.background = c;
      row.append(el("span", "." + k), fill, el("span", `${sec[k] ?? "–"} bytes`, "n")); box.append(row);
    });

    const r = s.run || {};
    $("run-out").textContent = r.ok === undefined ? "" :
      (r.stdout || "") + (r.stderr ? `\n[stderr]\n${r.stderr}` : "") +
      `\n[exit code ${r.exit_code ?? "–"}${r.timed_out ? ", stopped: time limit" : ""}]`;
  }

  // ---- talk to the local helper ----
  async function rebuild() {
    const mine = ++seq, started = performance.now();
    markStages("busy"); setStatus("building…");
    try {
      const resp = await fetch("/build", { method: "POST", headers: { "Content-Type": "application/json", "X-LearnC-Token": token }, body: JSON.stringify({ code: code.value }) });
      const data = await resp.json().catch(() => ({ error: `HTTP ${resp.status}` }));
      if (mine !== seq) return; // a newer keystroke already started another build
      if (resp.status === 501) { markStages(null); return setStatus("Your turn: " + data.error, "todo"); }
      if (!resp.ok) { markStages(null); return setStatus(data.error || `HTTP ${resp.status}`, "error"); }
      render(data);
      setStatus(`built in ${Math.round(performance.now() - started)} ms`);
    } catch (e) {
      if (mine === seq) { markStages(null); setStatus("cannot reach the local server: is server.py running?", "error"); }
    }
  }

  code.addEventListener("input", () => { drawGutter(); clearTimeout(timer); timer = setTimeout(rebuild, 300); });
  code.addEventListener("keydown", (e) => { // Tab inserts 4 spaces instead of leaving the editor
    if (e.key !== "Tab") return; e.preventDefault();
    const { selectionStart: a, selectionEnd: b } = code;
    code.setRangeText("    ", a, b, "end"); code.dispatchEvent(new Event("input"));
  });

  // Deep link to a tab: #token=...&tab=compile
  const startTab = new URLSearchParams(location.hash.slice(1)).get("tab");
  if (startTab) document.querySelector(`.tabs button[data-panel="${CSS.escape(startTab)}"]`)?.click();

  drawGutter();
  if (!token) setStatus("No token in the URL. Open the exact link server.py printed.", "error"); else rebuild();
})();
