const ZONES_16_SPEC = [
  {code:"N",start:348.75},{code:"NNE",start:11.25},{code:"NE",start:33.75},{code:"ENE",start:56.25},
  {code:"E",start:78.75},{code:"ESE",start:101.25},{code:"SE",start:123.75},{code:"SSE",start:146.25},
  {code:"S",start:168.75},{code:"SSW",start:191.25},{code:"SW",start:213.75},{code:"WSW",start:236.25},
  {code:"W",start:258.75},{code:"WNW",start:281.25},{code:"NW",start:303.75},{code:"NNW",start:326.25}
];
const PADAS_32_CODES = [
  "N5","N6","N7","N8","E1","E2","E3","E4","E5","E6","E7","E8",
  "S1","S2","S3","S4","S5","S6","S7","S8","W1","W2","W3","W4",
  "W5","W6","W7","W8","N1","N2","N3","N4"
];

// Distinct Color & Label per Object Category
const CATEGORY_META = {
  entrance:  { label: "Main Door",     color: "#0ea5e9", short: "DR" },
  wc_seat:   { label: "Toilet / WC",   color: "#a855f7", short: "WC" },
  pooja:     { label: "Pooja Room",    color: "#f59e0b", short: "PJ" },
  gas_stove: { label: "Kitchen/Stove", color: "#f97316", short: "KT" },
  bed:       { label: "Bed/Bedroom",   color: "#6366f1", short: "BD" },
  staircase: { label: "Staircase",     color: "#14b8a6", short: "ST" },
  lift:      { label: "Lift",          color: "#ec4899", short: "LF" },
  living:    { label: "Living/Dining", color: "#84cc16", short: "LV" },
};

let state = {
  property: {
    name: "Smith Residence", owner: "Smith", location: "Bengaluru, India",
    plot_width: 40.0, plot_length: 60.0, unit: "feet", facing: "North", north_deviation: 0,
    plot_polygon: null,
    rooms: []
  },
  birth: null,
  analysis: null,
  floorPlanUploaded: false,
  tracingPlot: false,
  tracedCornersSvg: [],
  protractorLocked: false,
  analyzed: false,
  selectedMarkType: "entrance",
  pages: [],
  centerOffsetX: 0,
  centerOffsetY: 0,
  scale: 1.0,
  opacity: 0.85,
  dragMode: null,
  dragStartClientX: 0, dragStartClientY: 0, dragStartOffsetX: 0, dragStartOffsetY: 0,
};

function dirVec(compassDeg, ndev) {
  const rad = ((compassDeg + ndev) % 360) * Math.PI / 180;
  return { dx: -Math.sin(rad), dy: Math.cos(rad) };
}

function openInputsModal() { document.getElementById("inputsModal").classList.remove("hidden"); }

function saveInputsOnly() {
  state.property.name = document.getElementById("inName").value || "Smith Residence";
  state.property.owner = document.getElementById("kpName").value || "Smith";
  state.property.facing = document.getElementById("inFacing").value;
  state.property.plot_width = parseFloat(document.getElementById("inW").value) || 40;
  state.property.plot_length = parseFloat(document.getElementById("inL").value) || 60;

  const dob = document.getElementById("kpDob").value;
  const latStr = document.getElementById("kpLat").value;
  const lonStr = document.getElementById("kpLon").value;
  if (dob && latStr !== "" && lonStr !== "") {
    const [y, m, d] = dob.split("-").map(Number);
    const [hh, mm] = (document.getElementById("kpTime").value || "06:30").split(":").map(Number);
    state.birth = {
      name: document.getElementById("kpName").value || "Smith",
      year: y, month: m, day: d, hour: hh, minute: mm,
      tz_offset_hours: parseFloat(document.getElementById("kpTz").value) || 5.5,
      latitude: parseFloat(latStr), longitude: parseFloat(lonStr),
    };
  } else {
    state.birth = null;
  }
  document.getElementById("inputsModal").classList.add("hidden");
  document.getElementById("step1Badge").className = "step done";
  document.getElementById("step2Badge").className = "step active";
  document.getElementById("hudLive").textContent = "Inputs saved. Now upload your floor plan (PDF/PNG/JPEG).";
}

function getFloorSchedule() {
  return [
    { floor: "Stilt Floor",  houses: 0, description: document.getElementById("fl0").value },
    { floor: "First Floor",  houses: parseInt(document.getElementById("fl1").value) || 0, description: "Independent houses (Stilt + G+3)" },
    { floor: "Second Floor", houses: parseInt(document.getElementById("fl2").value) || 0, description: "Independent houses (Stilt + G+3)" },
    { floor: "Third Floor",  houses: parseInt(document.getElementById("fl3").value) || 0, description: "Independent houses (Stilt + G+3)" },
    { floor: "Fourth Floor", houses: parseInt(document.getElementById("fl4").value) || 0, description: "Independent houses (Stilt + G+3)" },
  ];
}

async function handleFloorPlanUpload(evt) {
  const files = evt.target.files;
  if (!files || !files.length) return;
  const fd = new FormData();
  for (const f of files) fd.append("files", f);
  const res = await fetch("/api/v1/floorplans/upload", { method: "POST", body: fd });
  const data = await res.json();
  state.pages = data.pages || [];
  if (!state.pages.length) return;

  state.floorPlanUploaded = true;
  state.protractorLocked = false;
  state.tracingPlot = false;
  state.tracedCornersSvg = [];
  state.property.plot_polygon = null;
  state.analyzed = false;
  state.centerOffsetX = 0;
  state.centerOffsetY = 0;

  const sel = document.getElementById("pageSelect");
  sel.innerHTML = state.pages.map((p, i) => `<option value="${i}">${p.label}</option>`).join("");
  sel.style.display = "inline-block";

  document.getElementById("emptyState").style.display = "none";
  document.getElementById("stage").style.display = "block";
  document.getElementById("fpImg").src = state.pages[0].data_url;

  syncControlStates();
  document.getElementById("hudLive").textContent = "Align protractor center & North rotation, then click OK — Lock Protractor.";
  renderProtractorOverlay();
}

function switchFloorPage() {
  const idx = parseInt(document.getElementById("pageSelect").value) || 0;
  if (state.pages[idx]) document.getElementById("fpImg").src = state.pages[idx].data_url;
}

function toggleTracePlotMode() {
  if (!state.floorPlanUploaded || state.protractorLocked) return;
  state.tracingPlot = !state.tracingPlot;
  syncControlStates();
  document.getElementById("hudLive").textContent = state.tracingPlot
    ? "TRACE MODE: Click each corner of your plot boundary on the floor plan."
    : "Trace mode off. Click OK — Lock Protractor when ready.";
}

function clearTracedPlot() {
  state.tracedCornersSvg = [];
  state.property.plot_polygon = null;
  renderProtractorOverlay();
}

function syncTracedPolygonToEngine() {
  if (state.tracedCornersSvg.length < 3) { state.property.plot_polygon = null; return; }
  let sumX = 0, sumY = 0;
  for (const p of state.tracedCornersSvg) { sumX += p.x; sumY += p.y; }
  const cx = sumX / state.tracedCornersSvg.length;
  const cy = sumY / state.tracedCornersSvg.length;
  state.centerOffsetX = Math.round(cx - 400);
  state.centerOffsetY = Math.round(cy - 400);
  document.getElementById("cxSlider").value = state.centerOffsetX;
  document.getElementById("cySlider").value = state.centerOffsetY;
  document.getElementById("cxVal").textContent = state.centerOffsetX + " px";
  document.getElementById("cyVal").textContent = state.centerOffsetY + " px";

  const rZone = 195 * state.scale * 0.9;
  const pw = state.property.plot_width, pl = state.property.plot_length;
  state.property.plot_polygon = state.tracedCornersSvg.map(pt => {
    const xNorm = -(pt.x - cx) / rZone;
    const yNorm = +(pt.y - cy) / rZone;
    return [Number(((xNorm + 1) * 0.5 * pw).toFixed(3)), Number(((yNorm + 1) * 0.5 * pl).toFixed(3))];
  });
}

function selectMarkType(rtype, btnEl) {
  state.selectedMarkType = rtype;
  document.querySelectorAll(".mark-btn").forEach(b => b.classList.remove("active"));
  if (btnEl) btnEl.classList.add("active");
  const meta = CATEGORY_META[rtype] || { label: rtype };
  document.getElementById("hudLive").textContent = `Active Tool: ${meta.label}. Click on the floor plan to place point(s).`;
}

function undoLastMarker() {
  if (!state.property.rooms.length) return;
  state.property.rooms.pop();
  renderProtractorOverlay();
}

function clearFloorMarkers() {
  state.property.rooms = [];
  state.analyzed = false;
  document.getElementById("summaryBar").style.display = "none";
  document.getElementById("objList").innerHTML = "";
  document.getElementById("remList").innerHTML = "";
  renderProtractorOverlay();
}

function toggleProtractorLock() {
  if (!state.floorPlanUploaded) return;
  state.tracingPlot = false;
  state.protractorLocked = !state.protractorLocked;
  if (state.tracedCornersSvg.length >= 3) syncTracedPolygonToEngine();
  syncControlStates();
  renderProtractorOverlay();
  document.getElementById("hudLive").textContent = state.protractorLocked
    ? "Protractor LOCKED! Pick a color-coded tool on the left (Main Door, Toilet, Pooja, Stove, Bed, Stairs, Lift) and click on the plan."
    : "Protractor UNLOCKED. Drag center or rotate red N 0° handle.";
}

function syncControlStates() {
  const canAdjust = state.floorPlanUploaded && !state.protractorLocked;
  ["cxSlider","cySlider","rotSlider","rotNum","scaleSlider","opacSlider","btnTracePlot","btnTraceSide","btnClearPlot"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.disabled = !canAdjust;
  });
  document.querySelectorAll(".nudge-btn").forEach(b => b.disabled = !canAdjust);
  document.querySelectorAll(".mark-btn").forEach(b => b.disabled = !state.protractorLocked);
  document.getElementById("btnUndoMark").disabled = !state.protractorLocked;
  document.getElementById("btnClearMarks").disabled = !state.protractorLocked;

  const traceText = state.tracingPlot ? "Done Tracing Corners" : "Trace Plot Corners";
  document.getElementById("btnTracePlot").textContent = traceText;
  document.getElementById("btnTraceSide").textContent = traceText;
  document.getElementById("btnTraceSide").className = state.tracingPlot ? "confirm-btn" : "secondary";

  document.getElementById("btnLockProtractor").disabled = !state.floorPlanUploaded;
  document.getElementById("btnLockSide").disabled = !state.floorPlanUploaded;
  document.getElementById("btnLockProtractor").textContent = state.protractorLocked ? "Unlock Protractor" : "OK — Lock Protractor";
  document.getElementById("btnLockSide").textContent = state.protractorLocked ? "Unlock to Re-Adjust" : "OK — Fix & Lock Protractor";
  document.getElementById("btnLockSide").className = state.protractorLocked ? "secondary" : "confirm-btn";

  document.getElementById("btnAnalyze").disabled = !state.protractorLocked;
  document.getElementById("btnDownloadPdf").disabled = !state.analyzed;

  const svg = document.getElementById("cadSvg");
  svg.style.cursor = (state.protractorLocked || state.tracingPlot) ? "crosshair" : "grab";
}

function setRotation(deg) {
  if (state.protractorLocked) return;
  let d = ((deg + 180) % 360 + 360) % 360 - 180;
  d = Math.round(d * 10) / 10;
  state.property.north_deviation = d;
  document.getElementById("rotSlider").value = d;
  document.getElementById("rotNum").value = d;
  renderProtractorOverlay();
}
function nudgeRotation(delta) { setRotation((state.property.north_deviation || 0) + delta); }
function setRotationFromInput() { setRotation(parseFloat(document.getElementById("rotNum").value) || 0); }

function updateProtractorOnly() {
  if (state.protractorLocked) return;
  state.centerOffsetX = parseInt(document.getElementById("cxSlider").value) || 0;
  state.centerOffsetY = parseInt(document.getElementById("cySlider").value) || 0;
  state.property.north_deviation = parseFloat(document.getElementById("rotSlider").value) || 0;
  state.scale = parseInt(document.getElementById("scaleSlider").value) / 100.0;
  state.opacity = parseInt(document.getElementById("opacSlider").value) / 100.0;

  document.getElementById("cxVal").textContent = state.centerOffsetX + " px";
  document.getElementById("cyVal").textContent = state.centerOffsetY + " px";
  document.getElementById("rotNum").value = state.property.north_deviation;
  document.getElementById("scaleVal").textContent = Math.round(state.scale * 100) + "%";
  document.getElementById("opacVal").textContent = Math.round(state.opacity * 100) + "%";
  renderProtractorOverlay();
}

function renderProtractorOverlay() {
  if (!state.floorPlanUploaded) return;
  const svg = document.getElementById("cadSvg");
  const cx = 400 + state.centerOffsetX;
  const cy = 400 + state.centerOffsetY;
  const rOuter = 315 * state.scale;
  const rPada = 258 * state.scale;
  const rZone = 195 * state.scale;
  const ndev = state.property.north_deviation || 0;
  const ringColor = state.protractorLocked ? "#22c55e" : "#38bdf8";

  let html = "";
  if (state.tracedCornersSvg.length >= 2) {
    const ptsStr = state.tracedCornersSvg.map(p => `${p.x},${p.y}`).join(" ");
    html += `<polygon points="${ptsStr}" fill="rgba(245,158,11,0.12)" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="6,4"/>`;
  }
  for (const pt of state.tracedCornersSvg) {
    html += `<circle cx="${pt.x}" cy="${pt.y}" r="5" fill="#f59e0b" stroke="#fff" stroke-width="1.5"/>`;
  }

  html += `<g opacity="${state.opacity}">`;
  html += `<circle cx="${cx}" cy="${cy}" r="${rOuter}" fill="none" stroke="${ringColor}" stroke-width="2.2"/>`;
  html += `<circle cx="${cx}" cy="${cy}" r="${rPada}" fill="none" stroke="#64748b" stroke-width="1.5"/>`;
  html += `<circle cx="${cx}" cy="${cy}" r="${rZone}" fill="none" stroke="#475569" stroke-width="1"/>`;
  html += `<line x1="${cx - 20}" y1="${cy}" x2="${cx + 20}" y2="${cy}" stroke="#f59e0b" stroke-width="2.2"/>`;
  html += `<line x1="${cx}" y1="${cy - 20}" x2="${cx}" y2="${cy + 20}" stroke="#f59e0b" stroke-width="2.2"/>`;

  for (let d = 0; d < 360; d += 5) {
    const v = dirVec(d, ndev);
    const inner = (d % 15 === 0) ? rOuter - 12 : rOuter - 6;
    html += `<line x1="${cx + inner*v.dx}" y1="${cy + inner*v.dy}" x2="${cx + rOuter*v.dx}" y2="${cy + rOuter*v.dy}" stroke="#94a3b8" stroke-width="${d % 15 === 0 ? 1.5 : 0.7}"/>`;
    if (d % 15 === 0) {
      const lx = cx + (rOuter + 18) * v.dx, ly = cy + (rOuter + 18) * v.dy;
      const isN = (d === 0), isS = (d === 180);
      const col = isN ? "#ef4444" : (isS ? "#38bdf8" : "#e2e8f0");
      const txt = isN ? "N 0°" : (isS ? "S 180°" : d + "°");
      html += `<text x="${lx}" y="${ly}" fill="${col}" font-size="${(isN||isS) ? 12 : 10}" font-weight="${(isN||isS) ? 'bold' : 'normal'}" text-anchor="middle" dominant-baseline="middle">${txt}</text>`;
    }
  }

  for (const z of ZONES_16_SPEC) {
    const v = dirVec(z.start, ndev);
    html += `<line x1="${cx}" y1="${cy}" x2="${cx + rPada*v.dx}" y2="${cy + rPada*v.dy}" stroke="#475569" stroke-width="1" stroke-dasharray="4,3"/>`;
    const mv = dirVec(z.start + 11.25, ndev);
    html += `<text x="${cx + rZone*0.78*mv.dx}" y="${cy + rZone*0.78*mv.dy}" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle" dominant-baseline="middle">${z.code}</text>`;
  }

  for (let i = 0; i < 32; i++) {
    const startDeg = i * 11.25;
    const v = dirVec(startDeg, ndev);
    html += `<line x1="${cx + rZone*v.dx}" y1="${cy + rZone*v.dy}" x2="${cx + rOuter*v.dx}" y2="${cy + rOuter*v.dy}" stroke="#334155" stroke-width="0.8"/>`;
    const mv = dirVec(startDeg + 5.625, ndev);
    const isBest = ["N3","N4","E3","E4","S3","S4","W3","W4"].includes(PADAS_32_CODES[i]);
    html += `<text x="${cx + ((rPada+rOuter)/2)*mv.dx}" y="${cy + ((rPada+rOuter)/2)*mv.dy}" fill="${isBest ? '#22c55e' : '#cbd5e1'}" font-size="9" font-weight="bold" text-anchor="middle" dominant-baseline="middle">${PADAS_32_CODES[i]}</text>`;
  }

  if (!state.protractorLocked) {
    const nv = dirVec(0, ndev);
    const hx = cx + (rOuter + 38) * nv.dx, hy = cy + (rOuter + 38) * nv.dy;
    html += `<line x1="${cx + rOuter*nv.dx}" y1="${cy + rOuter*nv.dy}" x2="${hx}" y2="${hy}" stroke="#ef4444" stroke-width="2.5"/>`;
    html += `<circle id="rotHandle" cx="${hx}" cy="${hy}" r="13" fill="#ef4444" stroke="#ffffff" stroke-width="2.5" style="cursor:ew-resize"/>`;
    html += `<text x="${hx}" y="${hy}" fill="#ffffff" font-size="10" font-weight="bold" text-anchor="middle" dominant-baseline="middle" style="pointer-events:none">↻</text>`;
  }
  html += `<circle cx="${cx}" cy="${cy}" r="6" fill="#f59e0b"/></g>`;

  // Draw Color-Coded Category Markers + Status Badge (✓ / ! / ✕)
  const pw = state.property.plot_width, pl = state.property.plot_length;
  for (const rm of state.property.rooms) {
    const meta = CATEGORY_META[rm.room_type] || { label: rm.name, color: "#38bdf8", short: "PT" };
    const xNorm = (rm.anchor[0] - pw / 2) / (pw / 2);
    const yNorm = (rm.anchor[1] - pl / 2) / (pl / 2);
    const sx = cx - xNorm * (rZone * 0.9);
    const sy = cy + yNorm * (rZone * 0.9);

    html += `<circle cx="${sx}" cy="${sy}" r="11" fill="${meta.color}" stroke="#ffffff" stroke-width="2.2"/>`;
    html += `<text x="${sx}" y="${sy}" fill="#ffffff" font-size="8.5" font-weight="bold" text-anchor="middle" dominant-baseline="middle">${meta.short}</text>`;

    if (state.analyzed && state.analysis) {
      const ev = state.analysis.room_analysis.find(x => x.room_id === rm.id);
      if (ev) {
        const sCol = ev.status === "PASS" ? "#22c55e" : (ev.status === "VIOLATION" ? "#ef4444" : "#eab308");
        const sSym = ev.status === "PASS" ? "✓" : (ev.status === "VIOLATION" ? "✕" : "!");
        html += `<circle cx="${sx + 10}" cy="${sy - 10}" r="7" fill="${sCol}" stroke="#0f172a" stroke-width="1.5"/>`;
        html += `<text x="${sx + 10}" y="${sy - 9.5}" fill="#ffffff" font-size="8.5" font-weight="bold" text-anchor="middle" dominant-baseline="middle">${sSym}</text>`;
      }
    }
  }
  svg.innerHTML = html;
}

async function confirmAndRunAnalysis() {
  if (!state.floorPlanUploaded || !state.protractorLocked) return;
  if (state.tracedCornersSvg.length >= 3) syncTracedPolygonToEngine();
  document.getElementById("hudLive").textContent = "Generating Consolidated MahaVastu Review...";

  state.analysis = await API.json("/api/v1/property/analyze", "POST", state.property);
  state.analyzed = true;

  if (state.birth) {
    const kpChartRes = await API.json("/api/v1/astrology/chart-svg", "POST", state.birth);
    document.getElementById("kpChartBox").innerHTML = kpChartRes.chart_svg;
    const corrRes = await API.json("/api/v1/astrology/correlate", "POST", {
      property_input: state.property, birth_details: state.birth,
    });
    const findings = (corrRes.correlation_analysis && corrRes.correlation_analysis.findings) || [];
    document.getElementById("kpImpactBox").innerHTML = findings.map(f => `
      <div class="card">
        <div><b>KP ${f.planet} -> Zone ${f.zone}</b> <span class="badge ${f.vastu_classification === 'POSITIVE' ? 'PASS' : 'VIOLATION'}">${f.vastu_balance}</span></div>
        <div style="font-size:11px;color:#cbd5e1;margin-top:3px">${f.what_to_do}</div>
      </div>`).join("");
  } else {
    document.getElementById("kpChartBox").innerHTML = "No KP Astrology birth details entered.";
    document.getElementById("kpImpactBox").innerHTML = "";
  }

  document.getElementById("analysisPlaceholder").style.display = "none";
  document.getElementById("btnDownloadPdf").disabled = false;
  document.getElementById("step2Badge").className = "step done";
  document.getElementById("step3Badge").className = "step active";
  document.getElementById("hudLive").textContent = `Consolidated Review Ready (ID: ${state.analysis.analysis_id}).`;

  renderProtractorOverlay();
  renderConsolidatedReview();
}

function renderConsolidatedReview() {
  if (!state.analysis) return;
  const rooms = state.analysis.room_analysis;

  // 1. Top Score Summary Bar
  const nPass = rooms.filter(r => r.status === "PASS").length;
  const nCaut = rooms.filter(r => r.status === "CAUTION").length;
  const nViol = rooms.filter(r => r.status === "VIOLATION").length;
  document.getElementById("cntPass").textContent = nPass;
  document.getElementById("cntCaut").textContent = nCaut;
  document.getElementById("cntViol").textContent = nViol;
  document.getElementById("summaryBar").style.display = "grid";

  // 2. Cut & Extended Zones
  const cuts = state.analysis.zone_analysis.filter(z => z.balance_status === "CUT");
  const exts = state.analysis.zone_analysis.filter(z => z.balance_status === "EXTENDED");
  const srcNote = state.property.plot_polygon ? "From traced plot boundary" : `From ${state.property.plot_width}x${state.property.plot_length} ft plot`;
  document.getElementById("cutExtBox").innerHTML = `
    <div style="font-size:11px;color:#38bdf8;margin-bottom:4px"><b>Cut &amp; Extended</b> (${srcNote})</div>
    <div><b>Extended:</b> ${exts.length ? exts.map(z => `<span class="badge CAUTION">${z.zone} (${z.area_pct}%)</span>`).join(" ") : "None"}</div>
    <div style="margin-top:4px"><b>Cut:</b> ${cuts.length ? cuts.map(z => `<span class="badge VIOLATION">${z.zone} (${z.area_pct}%)</span>`).join(" ") : "None"}</div>
  `;

  // 3. Grouped Consolidated Review by Category
  if (!rooms.length) {
    document.getElementById("objList").innerHTML = `<div class="card" style="color:#94a3b8">No points placed yet. Pick a color-coded tool on the left and click on the floor plan.</div>`;
  } else {
    const grouped = {};
    for (const r of rooms) {
      if (!grouped[r.room_type]) grouped[r.room_type] = [];
      grouped[r.room_type].push(r);
    }
    let html = "";
    for (const [rtype, items] of Object.entries(grouped)) {
      const meta = CATEGORY_META[rtype] || { label: rtype, color: "#38bdf8" };
      html += `<div class="card" style="border-left:4px solid ${meta.color}">
        <div style="font-weight:700;margin-bottom:5px;color:#f8fafc"><span class="cat-dot" style="background:${meta.color}"></span>${meta.label} (${items.length})</div>`;
      for (const r of items) {
        html += `<div style="padding:4px 0;border-top:1px solid #1e293b">
          <div><b>Zone ${r.primary_zone}</b> | Pada ${r.pada.code} (${r.pada.devta}) <span class="badge ${r.status}">${r.status}</span></div>
          <div style="font-size:11px;color:#94a3b8">${r.explanation}</div>
        </div>`;
      }
      html += `</div>`;
    }
    document.getElementById("objList").innerHTML = html;
  }

  // 4. Consolidated Priority Remedies
  document.getElementById("remList").innerHTML = state.analysis.remedies.length
    ? `<h2>Priority MahaVastu Fixes (${state.analysis.remedies.length})</h2>` + state.analysis.remedies.map(m => `
      <div class="card" style="border-left:4px solid #ef4444">
        <div><b>${m.title}</b> <span class="badge CAUTION">${m.remedy_type}</span></div>
        <div style="font-size:11px;color:#cbd5e1;margin-top:3px">${m.description}</div>
      </div>`).join("")
    : (rooms.length ? `<div class="card" style="border-left:4px solid #22c55e;color:#dcfce7">All placed points satisfy MahaVastu rules!</div>` : "");
}

async function downloadCompactPDF() {
  if (!state.analyzed) return;
  const blob = await API.blob("/api/v1/reports/compact", {
    property_input: state.property,
    birth_details: state.birth,
    floor_schedule: getFloorSchedule(),
    uploaded_pages: state.pages,
    protractor_config: {
      center_offset_x: state.centerOffsetX, center_offset_y: state.centerOffsetY,
      scale: state.scale, opacity: state.opacity, north_deviation: state.property.north_deviation,
    },
  });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${state.property.name.replace(/\s+/g, "_")}_Floor_by_Floor_Report.pdf`;
  a.click();
}

document.addEventListener("DOMContentLoaded", () => {
  const svg = document.getElementById("cadSvg");

  svg.addEventListener("mousedown", (e) => {
    if (!state.floorPlanUploaded || state.protractorLocked || state.tracingPlot) return;
    if (e.target && e.target.id === "rotHandle") {
      state.dragMode = "rotate";
      svg.style.cursor = "ew-resize";
    } else {
      state.dragMode = "move";
      state.dragStartClientX = e.clientX;
      state.dragStartClientY = e.clientY;
      state.dragStartOffsetX = state.centerOffsetX;
      state.dragStartOffsetY = state.centerOffsetY;
      svg.style.cursor = "grabbing";
    }
  });

  window.addEventListener("mousemove", (e) => {
    if (!state.dragMode) return;
    const rect = svg.getBoundingClientRect();
    if (state.dragMode === "move") {
      const scaleToSvg = 800 / rect.width;
      const dx = Math.round((e.clientX - state.dragStartClientX) * scaleToSvg);
      const dy = Math.round((e.clientY - state.dragStartClientY) * scaleToSvg);
      state.centerOffsetX = Math.max(-300, Math.min(300, state.dragStartOffsetX + dx));
      state.centerOffsetY = Math.max(-300, Math.min(300, state.dragStartOffsetY + dy));
      document.getElementById("cxSlider").value = state.centerOffsetX;
      document.getElementById("cySlider").value = state.centerOffsetY;
      document.getElementById("cxVal").textContent = state.centerOffsetX + " px";
      document.getElementById("cyVal").textContent = state.centerOffsetY + " px";
      renderProtractorOverlay();
    } else if (state.dragMode === "rotate") {
      const cxPx = rect.left + ((400 + state.centerOffsetX) / 800) * rect.width;
      const cyPx = rect.top + ((400 + state.centerOffsetY) / 800) * rect.height;
      const deg = Math.round(Math.atan2(-(e.clientX - cxPx), e.clientY - cyPx) * 180 / Math.PI);
      setRotation(deg);
    }
  });

  window.addEventListener("mouseup", () => {
    if (!state.dragMode) return;
    state.dragMode = null;
    svg.style.cursor = state.protractorLocked ? "crosshair" : "grab";
  });

  svg.addEventListener("click", (e) => {
    if (!state.floorPlanUploaded) return;
    const rect = svg.getBoundingClientRect();
    const svgX = Math.round(((e.clientX - rect.left) / rect.width) * 800);
    const svgY = Math.round(((e.clientY - rect.top) / rect.height) * 800);

    if (state.tracingPlot && !state.protractorLocked) {
      state.tracedCornersSvg.push({ x: svgX, y: svgY });
      if (state.tracedCornersSvg.length >= 3) syncTracedPolygonToEngine();
      document.getElementById("hudLive").textContent = `Traced ${state.tracedCornersSvg.length} plot corner(s).`;
      renderProtractorOverlay();
      return;
    }

    if (!state.protractorLocked) return;
    const cxPx = ((400 + state.centerOffsetX) / 800) * rect.width;
    const cyPx = ((400 + state.centerOffsetY) / 800) * rect.height;
    const rZonePx = ((195 * state.scale * 0.9) / 800) * rect.width;
    const xNorm = -(e.clientX - rect.left - cxPx) / rZonePx;
    const yNorm = +(e.clientY - rect.top - cyPx) / rZonePx;
    const ax = Number(((xNorm + 1) * 0.5 * state.property.plot_width).toFixed(2));
    const ay = Number(((yNorm + 1) * 0.5 * state.property.plot_length).toFixed(2));
    const rtype = state.selectedMarkType;
    const meta = CATEGORY_META[rtype] || { label: rtype };
    const curIdx = parseInt(document.getElementById("pageSelect").value) || 0;
    const curFloor = (state.pages[curIdx] && state.pages[curIdx].label) || "Floor 1";

    state.property.rooms.push({
      id: "m" + Date.now(), name: meta.label, room_type: rtype, floor: curFloor, anchor: [ax, ay]
    });
    document.getElementById("hudLive").textContent = `Placed ${meta.label} (${state.property.rooms.length} total). Click "Get Consolidated Review" when done.`;
    renderProtractorOverlay();
  });
});
