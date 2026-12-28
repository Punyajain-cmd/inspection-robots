(function () {
  "use strict";
  const D = window.STUDY;
  const G = 9.80665;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (v, d = 1) => (Number.isFinite(v) ? v.toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: 0 }) : "∞");
  const label = (k) => k.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());

  document.querySelectorAll("[data-jump]").forEach((a) =>
    a.addEventListener("click", (e) => {
      e.preventDefault();
      $(a.getAttribute("href").slice(1)).scrollIntoView({ behavior: "smooth" });
    })
  );

  const count = (p) => D.sheets.filter((s) => s.number.startsWith(p)).length;
  $("stats").innerHTML = [
    [D.sheets.length, "CAD layouts"],
    [D.fleet.length, "Inspection machines"],
    [count("FS"), "Field-support units"],
    [count("TR"), "Test rigs"],
    [count("MF"), "Shop machines"],
  ].map(([n, t]) => `<div class="stat"><b>${n}</b><span>${t}</span></div>`).join("");

  // Gallery
  let filter = "all";
  let expanded = false;
  function renderGrid() {
    const q = $("search").value.trim().toLowerCase();
    const rows = D.sheets.filter((s) => {
      if (filter === "new" && !s.isNew) return false;
      if (filter !== "all" && filter !== "new" && !s.number.startsWith(filter)) return false;
      return !q || `${s.number} ${s.title} ${s.notes.join(" ")}`.toLowerCase().includes(q);
    });
    $("count").textContent = rows.length ? `${rows.length} layout${rows.length === 1 ? "" : "s"}` : "No layouts match this search.";
    const shown = expanded || q ? rows : rows.slice(0, 15);
    $("more").hidden = shown.length === rows.length;
    $("more").textContent = `Show all ${rows.length} layouts`;
    $("grid").innerHTML = shown.map((s) => `
      <button class="card" data-file="${esc(s.file)}">
        <img src="${s.img}" alt="" loading="lazy" />
        <span class="num">${esc(s.number)}${s.isNew ? ' <span class="tag">New</span>' : ""}</span>
        <span class="title">${esc(s.title)}</span>
        <span class="env">${s.l} × ${s.w} × ${s.h} mm</span>
      </button>`).join("");
  }
  $("filters").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-f]");
    if (!b) return;
    filter = b.dataset.f;
    document.querySelectorAll("#filters button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    renderGrid();
  });
  $("search").addEventListener("input", renderGrid);
  $("more").addEventListener("click", () => { expanded = true; renderGrid(); });
  $("grid").addEventListener("click", (e) => {
    const c = e.target.closest(".card");
    if (c) openDetail(c.dataset.file);
  });
  function openDetail(file) {
    const s = D.sheets.find((x) => x.file === file);
    const r = D.fleet.find((x) => x.sheet === s.number);
    const rows = [["Measured solid", `${s.l} × ${s.w} × ${s.h} mm`], ["Sheet scale", s.scale], ...s.spec];
    if (r) rows.push(["Motion", label(r.locomotion)], ["Range target", `${r.range_m} m`], ["Power", r.power]);
    const repo = "https://github.com/Punyajain-cmd/inspection-robots/blob/main/cad/out/";
    $("detail-body").innerHTML = `
      <button class="close" aria-label="Close" id="close">×</button>
      <p class="muted" style="margin:0">${esc(s.number)}</p>
      <h2 id="detail-title">${esc(s.title)}</h2>
      <img src="${s.img}" alt="${esc(s.title)} pictorial" />
      <table>${rows.map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</table>
      <ol class="tight">${s.notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ol>
      <p><a href="${repo}drawings/${s.file}.pdf">Drawing sheet (PDF)</a> · <a href="${repo}step/${s.file}.step">STEP</a> · <a href="${repo}freecad/${s.file}.FCStd">FreeCAD</a></p>`;
    $("close").addEventListener("click", () => $("detail").close());
    $("detail").showModal();
  }
  $("detail").addEventListener("click", (e) => { if (e.target === $("detail")) $("detail").close(); });
  renderGrid();

  // Planner, mirrors inspectkit.planner
  const kinds = [...new Set(D.fleet.flatMap((r) => r.assets))].sort();
  $("kind").innerHTML = kinds.map((k) => `<option value="${k}"${k === "culvert" ? " selected" : ""}>${label(k)}</option>`).join("");
  $("defect").innerHTML += Object.entries(D.codes).filter(([k]) => k !== "REF").map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join("");

  function evaluate(r, a) {
    const blockers = [], reasons = [`designed for ${label(a.kind).toLowerCase()}`];
    let score = r.assets[0] === a.kind ? 50 : 35;
    if (a.access < r.min_access_mm) blockers.push(`needs ${r.min_access_mm} mm access`);
    if (a.access > r.max_access_mm) blockers.push(`works up to ${r.max_access_mm} mm`);
    if (!r.water.includes(a.water)) blockers.push(`not for ${a.water} conditions`);
    if (a.hazardous && !r.hazardous) blockers.push("no hazardous-area powertrain");
    if (a.length > r.range_m) { score -= 15; reasons.push(`range ${r.range_m} m, needs more than one access`); } else score += 10;
    if (a.defect) {
      if (r.defects.includes(a.defect)) { score += 30; reasons.push(`covers ${a.defect}`); } else blockers.push("no sensor for the requested defect");
    }
    return { r, score, reasons, blockers };
  }
  function link(r, a) {
    if (r.power === "tether" || r.power === "hydraulic") return "fiber or copper in the tether";
    if (a.metal && a.water === "dry") {
      const fc = (1.841 * 299792458) / (Math.PI * a.access / 1000);
      if (fc < 900e6) return `UHF radio, pipe waveguide cutoff ${Math.round(fc / 1e6)} MHz`;
    }
    return a.water === "flooded" ? "acoustic telemetry, imagery on retrieval" : "radio line of sight, store on board";
  }
  function runPlan() {
    const f = $("plan-form").elements;
    const a = { kind: f.kind.value, water: f.water.value, access: +f.access.value, length: +f.span.value, defect: f.defect.value, bends: +f.bends.value || 0, hazardous: f.hazardous.checked, metal: f.metal.checked };
    if (!(a.access > 0 && a.length > 0)) { $("plan-out").innerHTML = '<span class="bad">Enter a positive access size and length.</span>'; return; }
    const all = D.fleet.filter((r) => r.assets.includes(a.kind)).map((r) => evaluate(r, a));
    const ok = all.filter((c) => !c.blockers.length).sort((x, y) => y.score - x.score);
    const rej = all.filter((c) => c.blockers.length);
    const rejHtml = rej.length ? `<p style="margin:10px 0 0"><b>Rejected</b></p><ul class="tight">${rej.map((c) => `<li>${esc(c.r.name)}: ${esc(c.blockers.join("; "))}</li>`).join("")}</ul>` : "";
    if (!ok.length) { $("plan-out").innerHTML = `<b class="big bad">No suitable machine</b>${rejHtml}`; return; }
    const best = ok[0], r = best.r;
    const legs = Math.max(1, Math.ceil(Math.floor(a.length) / Math.floor(r.range_m)));
    const hours = ((2 * a.length) / r.speed_mps + 1800 * legs) / 3600;
    const tension = r.power === "tether" ? 5 * Math.exp(0.2 * a.bends * Math.PI / 2) : 0;
    const sheet = D.sheets.find((s) => s.number === r.sheet);
    $("plan-out").innerHTML = `
      <b class="big">${esc(r.name)}</b> <span class="muted">${r.sheet} · ${esc(r.role)}</span>
      <ul class="tight">
        <li>${esc(best.reasons.join("; "))}</li>
        <li>${legs} leg${legs > 1 ? "s" : ""}, about ${fmt(hours, 1)} h</li>
        <li>Sensors: ${esc(r.sensors.join(", "))}</li>
        <li>Link: ${esc(link(r, a))}</li>
        ${tension ? `<li>Tether tension from 5 N base: ${fmt(tension)} N</li>` : ""}
        <li>Support: ${r.support.map((s) => `${s} ${esc(D.support[s])}`).join(", ")}</li>
        ${ok.length > 1 ? `<li>Alternatives: ${ok.slice(1).map((c) => esc(c.r.name)).join(", ")}</li>` : ""}
      </ul>
      ${sheet ? `<a href="#" data-open="${sheet.file}">View layout</a>` : ""}${rejHtml}`;
  }
  $("plan-out").addEventListener("click", (e) => {
    const o = e.target.closest("[data-open]");
    if (o) { e.preventDefault(); openDetail(o.dataset.open); }
  });
  $("plan-form").addEventListener("input", runPlan);
  $("plan-form").addEventListener("change", runPlan);
  $("plan-form").addEventListener("submit", (e) => e.preventDefault());
  runPlan();

  // Calculators, mirror inspectkit.physics
  const calcs = [
    { t: "Tether capstan", f: [["base", "Base tension (N)", 2], ["mu", "Friction μ", 0.2], ["n", "90° bends", 10], ["lim", "Traction limit (N)", 40]],
      run: (v) => { const T = v.base * Math.exp(v.mu * v.n * Math.PI / 2); const max = v.mu > 0 && v.lim > v.base ? Math.floor(Math.log(v.lim / v.base) / (v.mu * Math.PI / 2) + 1e-12) : 0;
        return [`${fmt(T)} N`, `${T <= v.lim ? "Within" : "Above"} the traction limit. Up to ${max} bends.`, T <= v.lim]; } },
    { t: "Wall-press force", f: [["m", "Mass (kg)", 10], ["mu", "Friction μ", 0.4], ["d", "Tether drag (N)", 20], ["n", "Arms", 6]],
      run: (v) => [`${fmt((1.5 * (v.m * G + v.d)) / v.mu / v.n)} N`, "Per arm in a vertical pipe, safety factor 1.5."] },
    { t: "Magnet hold", f: [["m", "Mass (kg)", 9], ["mu", "Friction μ", 0.5], ["d", "Drag (N)", 10], ["have", "Available hold (N)", 450]],
      run: (v) => { const need = (2 * (v.m * G + v.d)) / v.mu; return [`${fmt(need, 0)} N`, `Needed on a vertical wall, safety factor 2. ${v.have >= need ? "Hold is enough." : "Hold is short."}`, v.have >= need]; } },
    { t: "Suction hold", f: [["p", "Vacuum (kPa)", 50], ["d", "Cup diameter (mm)", 62], ["n", "Cups", 4], ["e", "Efficiency", 0.7]],
      run: (v) => [`${fmt(v.p * 1000 * Math.PI * (v.d / 1000) ** 2 / 4 * v.n * v.e, 0)} N`, "Total holding force."] },
    { t: "Radio in a metal pipe", f: [["d", "Diameter (mm)", 600], ["f", "Radio frequency (MHz)", 868]],
      run: (v) => { const fc = (1.841 * 299792458) / (Math.PI * v.d / 1000) / 1e6; return [`${fmt(fc, 0)} MHz`, `TE11 cutoff. ${v.f > fc ? "The radio is above cutoff." : "The radio is below cutoff."}`, v.f > fc]; } },
    { t: "Access fit", f: [["w", "Width (mm)", 340], ["h", "Height (mm)", 183], ["o", "Opening (mm)", 450]],
      run: (v) => { const d = Math.hypot(v.w, v.h); return [`${fmt(d, 0)} mm`, `Diagonal. ${d <= v.o ? "Passes the opening." : "Does not pass the opening."}`, d <= v.o]; } },
    { t: "Camera scale", f: [["r", "Range (m)", 0.5], ["fov", "Field of view (°)", 60], ["px", "Pixels across", 3840]],
      run: (v) => [`${fmt((2 * v.r * Math.tan((v.fov * Math.PI) / 360) / v.px) * 1000, 3)} mm/px`, "Ground sample distance on a flat target."] },
    { t: "Hover power", f: [["m", "Mass (kg)", 1.2], ["d", "Rotor diameter (mm)", 96], ["n", "Rotors", 4], ["e", "Battery (Wh)", 40]],
      run: (v) => { const A = v.n * Math.PI * (v.d / 1000) ** 2 / 4; const P = (v.m * G) ** 1.5 / Math.sqrt(2 * 1.225 * A) / 0.6; return [`${fmt(P, 0)} W`, `About ${fmt((v.e * 0.8 / P) * 60)} min on 80% of the battery.`]; } },
  ];
  $("calcs").innerHTML = calcs.map((c, i) => `
    <form class="panel" data-c="${i}"><h3>${c.t}</h3><div class="fields">
      ${c.f.map(([k, l, d]) => `<label>${l}<input name="${k}" type="number" step="any" min="0" value="${d}" /></label>`).join("")}
    </div><div class="result" aria-live="polite"></div></form>`).join("");
  document.querySelectorAll("form[data-c]").forEach((form) => {
    const c = calcs[+form.dataset.c];
    const update = () => {
      const v = {};
      let valid = true;
      c.f.forEach(([k]) => { const raw = form.elements[k].value; v[k] = +raw; if (raw === "" || !(v[k] >= 0)) valid = false; });
      const out = form.querySelector(".result");
      if (!valid) { out.innerHTML = '<span class="bad">Enter non-negative numbers.</span>'; return; }
      const [big, note, ok] = c.run(v);
      if (big.includes("NaN") || big.includes("∞")) { out.innerHTML = '<span class="bad">Check the inputs.</span>'; return; }
      out.innerHTML = `<b class="big ${ok === undefined ? "" : ok ? "good" : "bad"}">${big}</b><br>${note}`;
    };
    form.addEventListener("input", update);
    form.addEventListener("submit", (e) => e.preventDefault());
    update();
  });

  // Chainage simulation
  let seed = 7;
  function rng(s) { return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function simulate() {
    const f = $("sim-form").elements;
    const L = Math.min(Math.max(+f.span.value || 60, 10), 200);
    const slip = Math.min(Math.max(+f.slip.value || 0, 0), 50) / 100;
    const J = Math.max(+f.joint.value || 6, 2);
    const nz = Math.max(+f.noise.value || 0.1, 0.02);
    const R = rng(seed++);
    const g = (m, s) => m + s * Math.sqrt(-2 * Math.log(R() || 1e-9)) * Math.cos(2 * Math.PI * R());
    const N = 300;
    let S = Array.from({ length: N }, () => g(0, 0.05)), K = Array.from({ length: N }, () => g(0.05, 0.08)), W = new Array(N).fill(1 / N);
    const est = () => { let m = 0; for (let i = 0; i < N; i++) m += S[i] * W[i]; let v = 0; for (let i = 0; i < N; i++) v += W[i] * (S[i] - m) ** 2; return [m, Math.sqrt(v)]; };
    const upd = (z, sg) => {
      const lw = S.map((s, i) => Math.log(W[i] + 1e-300) - 0.5 * ((s - z) / sg) ** 2);
      const pk = Math.max(...lw); const w = lw.map((x) => Math.exp(x - pk)); const tot = w.reduce((a, b) => a + b, 0);
      W = w.map((x) => x / tot);
      if (1 / W.reduce((a, b) => a + b * b, 0) < N / 2) {
        const nS = [], nK = []; let c = W[0], j = 0; const u0 = R() / N;
        for (let i = 0; i < N; i++) { const u = u0 + i / N; while (u > c && j < N - 1) c += W[++j]; nS.push(S[j]); nK.push(K[j]); }
        S = nS; K = nK; W = new Array(N).fill(1 / N);
      }
    };
    const pts = [[0, 0, 0, 0.05]];
    let s = 0, odo = 0, i = 0;
    const step = 0.5;
    while (s < L - 1e-9) {
      i++;
      const adv = Math.min(step, L - s), prev = s; s += adv;
      const ls = Math.min(Math.max(slip + 0.05 * Math.sin(s / 7) + g(0, 0.02), 0), 0.6);
      const tr = adv / (1 - ls); odo += tr;
      for (let k = 0; k < N; k++) { K[k] = Math.min(Math.max(K[k] + g(0, 0.01), -0.2), 0.8); S[k] += tr * (1 - K[k]) + g(0, 0.02 * tr + 1e-4); }
      if (i % 4 === 0) upd(s + g(0, nz), nz);
      const jn = Math.floor(s / J + 1e-9) * J;
      if (jn > prev + 1e-9 && jn > 0) {
        const off = s - jn; const [m, sg] = est(); const near = Math.round((m - off) / J) * J;
        if (near > 0 && Math.abs(near - (m - off)) <= Math.max(3 * sg, 0.5)) upd(near + off, 0.05);
      }
      const [m, sg] = est();
      pts.push([s, odo - s, m - s, sg]);
    }
    draw(pts, L);
    const rmse = (k) => Math.sqrt(pts.reduce((a, p) => a + p[k] ** 2, 0) / pts.length);
    $("sim-out").innerHTML = `Simulated RMS error: odometry <b>${fmt(rmse(1), 2)} m</b>, filter <b>${fmt(rmse(2), 3)} m</b>. Simulation only.`;
  }
  let last = null;
  window.addEventListener("resize", () => last && draw(...last));
  function draw(pts, L) {
    last = [pts, L];
    const c = $("sim"), dpr = window.devicePixelRatio || 1, w = c.clientWidth, h = c.clientHeight;
    c.width = w * dpr; c.height = h * dpr;
    const x = c.getContext("2d"); x.scale(dpr, dpr);
    const pad = { l: 48, r: 12, t: 12, b: 28 };
    const lo = Math.min(-0.5, ...pts.map((p) => Math.min(p[1], p[2] - 2 * p[3])));
    const hi = Math.max(0.5, ...pts.map((p) => Math.max(p[1], p[2] + 2 * p[3])));
    const X = (v) => pad.l + (v / L) * (w - pad.l - pad.r), Y = (v) => pad.t + ((hi - v) / (hi - lo)) * (h - pad.t - pad.b);
    x.font = "11px Segoe UI, sans-serif"; x.fillStyle = "#5b6573"; x.strokeStyle = "#e3e7ec";
    for (let k = 0; k <= 4; k++) { const v = lo + ((hi - lo) * k) / 4; x.beginPath(); x.moveTo(pad.l, Y(v)); x.lineTo(w - pad.r, Y(v)); x.stroke(); x.fillText(v.toFixed(1) + " m", 4, Y(v) + 4); }
    x.fillText("0 m", pad.l, h - 8); x.fillText(`${L} m`, w - pad.r - 34, h - 8);
    x.fillStyle = "rgba(159,187,224,0.5)"; x.beginPath();
    pts.forEach((p, i) => (i ? x.lineTo(X(p[0]), Y(p[2] + 2 * p[3])) : x.moveTo(X(p[0]), Y(p[2] + 2 * p[3]))));
    for (let i = pts.length - 1; i >= 0; i--) x.lineTo(X(pts[i][0]), Y(pts[i][2] - 2 * pts[i][3]));
    x.fill();
    [[1, "#c0392b"], [2, "#1d4e89"]].forEach(([k, col]) => { x.strokeStyle = col; x.lineWidth = 1.8; x.beginPath(); pts.forEach((p, i) => (i ? x.lineTo(X(p[0]), Y(p[k])) : x.moveTo(X(p[0]), Y(p[k])))); x.stroke(); });
  }
  $("sim-run").addEventListener("click", simulate);
  $("sim-form").addEventListener("submit", (e) => { e.preventDefault(); simulate(); });
  simulate();
})();
