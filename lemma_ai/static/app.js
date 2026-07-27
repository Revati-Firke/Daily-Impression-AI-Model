/* ================================================================
   Lemma Impressions AI — Frontend Application
   ================================================================ */

const $ = (id) => document.getElementById(id);

const fileInput = $("fileInput");
const dropZone = $("dropZone");
const fileInfo = $("fileInfo");
const analyzeBtn = $("analyzeBtn");
const loading = $("loading");
const results = $("results");
const uploadSection = $("uploadSection");

const COLORS = [
  "#6366f1",
  "#a78bfa",
  "#22d3ee",
  "#f59e0b",
  "#ef4444",
  "#22c55e",
  "#ec4899",
  "#14b8a6",
];

// ── File Selection ────────────────────────────────────────────

dropZone.addEventListener("click", () => fileInput.click());

["dragenter", "dragover"].forEach((evt) =>
  dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropZone.classList.add("dragover");
  }),
);
["dragleave", "drop"].forEach((evt) =>
  dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
  }),
);
dropZone.addEventListener("drop", (e) => {
  if (e.dataTransfer.files.length) {
    fileInput.files = e.dataTransfer.files;
    onFileSelect();
  }
});
fileInput.addEventListener("change", onFileSelect);

function onFileSelect() {
  if (!fileInput.files.length) return;
  const f = fileInput.files[0];
  $("fileName").textContent = f.name;
  $("fileSize").textContent = `(${(f.size / 1024 / 1024).toFixed(1)} MB)`;
  fileInfo.classList.add("show");
  analyzeBtn.classList.add("show");
}

// ── Upload & Analyze ──────────────────────────────────────────

analyzeBtn.addEventListener("click", async () => {
  if (!fileInput.files.length) return;
  uploadSection.style.display = "none";
  loading.classList.add("show");
  results.classList.remove("show");

  const fd = new FormData();
  fd.append("logfile", fileInput.files[0]);

  try {
    const res = await fetch("/analyze", { method: "POST", body: fd });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || "Server error");
    }
    render(await res.json());
  } catch (err) {
    results.innerHTML = `<div class="card"><div class="card-header"><span class="icon">❌</span><h3>Error</h3></div><p style="color:var(--text2)">${err.message}</p></div>`;
    results.classList.add("show");
  }
  loading.classList.remove("show");
});

function resetUpload() {
  results.classList.remove("show");
  uploadSection.style.display = "";
  fileInput.value = "";
  fileInfo.classList.remove("show");
  analyzeBtn.classList.remove("show");
}

// ══════════════════════════════════════════════════════════════
//  Render
// ══════════════════════════════════════════════════════════════

function render(data) {
  const t = data.totals;
  let h = "";

  h += `<button class="back-btn" onclick="resetUpload()">← Upload another file</button>`;
  h += renderDeviceBanner(t);
  h += renderStats(t);
  h += renderTabs();
  h += renderInsightsTab(data.insights);
  h += renderDailyTab(data.days);
  h += renderHHITab(data.hhi);

  results.innerHTML = h;
  results.classList.add("show");
  bindTabs();
}

function renderDeviceBanner(t) {
  return `<div class="device-banner"><div class="icon">🖥️</div><div class="info"><div class="label">Device ID</div><div class="id">${t.device_id}</div></div></div>`;
}

function renderStats(t) {
  return `
    <div class="stats">
      <div class="stat"><div class="num">${t.impressions.toLocaleString()}</div><div class="lbl">Total Impressions</div></div>
      <div class="stat"><div class="num">${t.days}</div><div class="lbl">Days Tracked</div></div>
      <div class="stat"><div class="num">${t.creatives}</div><div class="lbl">Creatives Served</div></div>
    </div>`;
}

function renderTabs() {
  return `
    <div class="tabs" id="mainTabs">
      <button class="tab active" data-tab="insights">📊 Insights</button>
      <button class="tab" data-tab="daily">📅 Daily Breakdown</button>
      <button class="tab" data-tab="hhi">🎯 Creative Mix</button>
    </div>`;
}

function bindTabs() {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document
        .querySelectorAll(".tab")
        .forEach((t) => t.classList.remove("active"));
      document
        .querySelectorAll(".tab-panel")
        .forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById("tab-" + tab.dataset.tab).classList.add("active");
    });
  });
}

// ── Insights Tab ──────────────────────────────────────────────

function renderInsightsTab(insights) {
  let h = `<div class="tab-panel active" id="tab-insights"><div class="card">`;
  insights.forEach((text) => {
    let cls = "dot";
    if (text.includes("🎯")) cls += " good";
    h += `<div class="insight"><div class="${cls}"></div><p>${text}</p></div>`;
  });
  h += `</div></div>`;
  return h;
}

// ── Daily Breakdown Tab ───────────────────────────────────────

function renderDailyTab(days) {
  let h = `<div class="tab-panel" id="tab-daily">`;
  days.forEach((day) => {
    h += `<div class="card">`;
    h += `
      <div class="card-header"><span class="icon">📅</span><h3>${day.date}</h3></div>
      <div style="display:flex;gap:16px;margin-bottom:14px;flex-wrap:wrap">
        <div><span style="font-size:1.4rem;font-weight:700">${day.total.toLocaleString()}</span>
          <span style="color:var(--text3);font-size:.8rem;margin-left:4px">impressions</span></div>
        <div style="color:var(--text3);font-size:.85rem;display:flex;align-items:center;gap:4px">
          ⏱ Peak: <b style="color:var(--text)">${day.peak_hour}</b></div>
      </div>`;
    h += renderCreatives(day.creatives);
    h += renderHourlyChart(day.hourly);
    h += `</div>`;
  });
  h += `</div>`;
  return h;
}

function renderCreatives(creatives) {
  const entries = Object.entries(creatives);
  if (!entries.length) return "";
  const total = entries.reduce((sum, [, cnt]) => sum + cnt, 0);
  let h = `<div style="margin-bottom:14px"><div style="font-size:.8rem;font-weight:600;color:var(--text3);margin-bottom:8px">CREATIVES</div>`;
  for (const [crid, cnt] of entries) {
    const pct = ((cnt / total) * 100).toFixed(1);
    const cls = pct > 50 ? "high" : pct > 25 ? "mid" : "low";
    h += `<div class="pbar" style="margin:5px 0"><span class="crid-tag" style="width:70px">${crid}</span><div class="pbar-track"><div class="pbar-fill ${cls}" style="width:${pct}%"></div></div><span class="pbar-val">${cnt}</span></div>`;
  }
  h += `</div>`;
  return h;
}

function renderHourlyChart(hourly) {
  const entries = Object.entries(hourly);
  if (!entries.length) return "";
  const maxH = Math.max(...entries.map(([, v]) => v));
  let h = `<div style="font-size:.8rem;font-weight:600;color:var(--text3);margin-bottom:8px">HOURLY IMPRESSIONS</div>`;
  for (const [hr, cnt] of entries) {
    const pct = ((cnt / maxH) * 100).toFixed(0);
    h += `<div class="hourly-row"><span class="hourly-label">${hr}</span><div class="hourly-bar-track"><div class="hourly-bar-fill" style="width:${pct}%">${cnt}</div></div></div>`;
  }
  return h;
}

// ── HHI Tab ───────────────────────────────────────────────────

function renderHHITab(hhi) {
  let h = `<div class="tab-panel" id="tab-hhi">`;
  if (!hhi) {
    h += `<div class="card"><p style="color:var(--text3)">No creative data available.</p></div>`;
  } else {
    const color =
      hhi.concentration === "High"
        ? "var(--red)"
        : hhi.concentration === "Low"
          ? "var(--green)"
          : "var(--amber)";
    h += `<div class="card">
      <div class="card-header"><span class="icon">🎯</span><h3>Creative Concentration (HHI)</h3></div>
      <p style="color:var(--text3);font-size:.85rem;margin-bottom:12px">
        The Herfindahl-Hirschman Index measures whether impressions are spread evenly across creatives or dominated by one.
      </p>
      <div style="display:flex;gap:16px;margin-bottom:16px;flex-wrap:wrap">
        <div class="forecast-item"><div class="val">${hhi.hhi.toFixed(3)}</div><div class="lbl">HHI Score</div></div>
        <div class="forecast-item"><div class="val" style="color:${color}">${hhi.concentration}</div><div class="lbl">Concentration</div></div>
      </div>
      <div style="font-size:.8rem;font-weight:600;color:var(--text3);margin-bottom:8px">CREATIVE SHARE</div>
      <div class="creative-shares">`;
    let ci = 0;
    for (const [crid, pct] of Object.entries(hhi.shares)) {
      h += `<div class="creative-chip"><span class="swatch" style="background:${COLORS[ci % COLORS.length]}"></span><span class="name">${crid}</span><span class="pct">${pct}%</span></div>`;
      ci++;
    }
    h += `</div></div>`;
  }
  h += `</div>`;
  return h;
}
