// VigIA EPP - frontend vanilla (D4). F4 completo: CU3 foto, CU1 video, CU2 historico.
// D14 tema naranja/azul con modo oscuro. D15 etiquetas en español solo en presentacion:
// el contrato de la API, los CSV de paridad y los umbrales D12 conservan la ontologia
// canonica del dataset. Ningun control de esta interfaz modifica umbrales del modelo.
"use strict";

const MAX_SIDE = 1280, JPEG_Q = 0.9;
const COLOR_OK = "#16a34a", COLOR_FAIL = "#dc2626";
const CLASES = ["Gloves", "Goggles", "Hardhat", "People", "Safety Vest"];
const ES = { Gloves:"Guantes", Goggles:"Lentes de seguridad", Hardhat:"Casco", People:"Persona", "Safety Vest":"Chaleco reflejante" };
const es = n => ES[n] || n;
const esList = a => (a || []).map(es).join(", ");
const $ = id => document.getElementById(id);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const now = () => performance.now();

const state = {
  tab: "foto",
  prefs: { theme:"auto", sound:true, motion:true, stroke:3, label:14, opacity:100, zoom:100,
           grid:false, labels:true, halo:true, mirror:true, interval:1200 },
  photo: { dataURL:null, canvas:null, result:null, ms:null },
  video: { running:false, raf:0, timer:0, stream:null, source:null, session:null,
           frames:0, alerts:0, last:null, ms:null, busy:false, el:null },
  hist: { items:[], hidden:new Set(), selected:new Set(), auto:0, undo:null },
  diag: { rows:[], v6:null, errors:[] },
  health: null
};
window.__vigia = state;

/* ---------- preferencias ---------- */
function loadPrefs() {
  try { Object.assign(state.prefs, JSON.parse(localStorage.getItem("vigia.prefs") || "{}")); } catch (e) {}
}
function savePrefs() {
  try { localStorage.setItem("vigia.prefs", JSON.stringify(state.prefs)); } catch (e) {}
}
function applyTheme() {
  const m = state.prefs.theme;
  const dark = m === "dark" || (m === "auto" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.documentElement.dataset.themeMode = m;
  $("themeLbl").textContent = m === "auto" ? "Auto" : (dark ? "Oscuro" : "Claro");
  $("btnTheme").querySelector(".ico").textContent = m === "auto" ? "◐" : (dark ? "☾" : "☀");
}
function applyMotion() {
  document.documentElement.dataset.motion = state.prefs.motion ? "normal" : "reduced";
}
function applyPrefsToUI() {
  const p = state.prefs;
  $("ctlStroke").value = p.stroke; $("ctlStrokeVal").textContent = p.stroke;
  $("ctlLabel").value = p.label; $("ctlLabelVal").textContent = p.label;
  $("ctlOpacity").value = p.opacity; $("ctlOpacityVal").textContent = p.opacity;
  $("ctlZoom").value = p.zoom; $("ctlZoomVal").textContent = p.zoom;
  $("ctlInterval").value = p.interval; $("ctlIntervalVal").textContent = (p.interval / 1000).toFixed(1);
  $("ctlGrid").checked = p.grid; $("ctlLabels").checked = p.labels;
  $("ctlHalo").checked = p.halo; $("ctlMirror").checked = p.mirror;
  $("ctlMotion").checked = !p.motion;
  $("btnSound").setAttribute("aria-pressed", String(p.sound));
  $("btnSound").querySelector(".ico").textContent = p.sound ? "◉" : "◌";
  applyZoom();
}
function applyZoom() { $("viewWrap").style.width = state.prefs.zoom + "%"; }

/* ---------- sonido de alerta (ligado a un evento visible) ---------- */
let actx = null;
function beep() {
  if (!state.prefs.sound) return;
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    if (actx.state === "suspended") actx.resume();
    const t = actx.currentTime;
    [880, 620].forEach((f, i) => {
      const o = actx.createOscillator(), g = actx.createGain();
      o.type = "triangle"; o.frequency.value = f;
      g.gain.setValueAtTime(0.0001, t + i * 0.16);
      g.gain.exponentialRampToValueAtTime(0.16, t + i * 0.16 + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.16 + 0.15);
      o.connect(g); g.connect(actx.destination); o.start(t + i * 0.16); o.stop(t + i * 0.16 + 0.16);
    });
  } catch (e) {}
}

/* ---------- utilidades ---------- */
function toast(msg, undoFn) {
  $("toastMsg").textContent = msg;
  $("btnUndo").hidden = !undoFn;
  state.hist.undo = undoFn || null;
  $("toast").hidden = false;
  clearTimeout(toast._t);
  toast._t = setTimeout(() => { $("toast").hidden = true; state.hist.undo = null; }, 6000);
}
function say(msg) { $("srLive").textContent = msg; }
function download(name, data, type) {
  const blob = data instanceof Blob ? data : new Blob([data], { type: type || "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
function fmtTime(ts) {
  if (ts == null || ts === "") return "—";
  let d;
  if (typeof ts === "number") d = new Date(ts < 1e12 ? ts * 1000 : ts);
  else d = new Date(ts);
  if (isNaN(d)) return String(ts);
  return d.toLocaleString("es-MX", { hour12: false });
}
function contrast(a, b) {
  const L = h => {
    h = h.replace("#", "");
    if (h.length === 3) h = h.split("").map(c => c + c).join("");
    const v = [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) / 255)
      .map(c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
  };
  const x = L(a), y = L(b), hi = Math.max(x, y), lo = Math.min(x, y);
  return (hi + 0.05) / (lo + 0.05);
}
function rgbToHex(s) {
  const m = (s || "").match(/\d+/g);
  if (!m) return "#000000";
  return "#" + m.slice(0, 3).map(n => (+n).toString(16).padStart(2, "0")).join("");
}

/* ---------- estado del servicio ---------- */
async function fetchHealth() {
  try {
    const r = await fetch("/health", { cache: "no-store" });
    const h = await r.json();
    state.health = h;
    try { localStorage.setItem("vigia.lastHealth", JSON.stringify({ h, t: Date.now() })); } catch (e) {}
    $("statusDot").className = "dot dot-ok";
    $("statusTxt").textContent = `build ${h.build || "?"} | rss ${h.rss_mb != null ? h.rss_mb + " MB" : "n/d"} | incidencias ${h.incidents_total != null ? h.incidents_total : "n/d"}`;
    return h;
  } catch (e) {
    $("statusDot").className = "dot dot-bad";
    let cached = null;
    try { cached = JSON.parse(localStorage.getItem("vigia.lastHealth") || "null"); } catch (x) {}
    $("statusTxt").textContent = cached ? `sin red | ultimo build ${cached.h.build}` : "estado no disponible";
    return null;
  }
}

/* ---------- imagen canonica ---------- */
function canonical(img) {
  const s = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth || img.width, img.naturalHeight || img.height));
  const w = Math.round((img.naturalWidth || img.width) * s), h = Math.round((img.naturalHeight || img.height) * s);
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  c.getContext("2d").drawImage(img, 0, 0, w, h);
  return { canvas: c, dataURL: c.toDataURL("image/jpeg", JPEG_Q) };
}
function loadFile(file) {
  if (!file || !/^image\/(jpeg|png)$/.test(file.type)) { setMsg("Formato no soportado. Usa JPG o PNG.", true); return; }
  setMsg("Cargando imagen...");
  const fr = new FileReader();
  fr.onload = e => {
    const img = new Image();
    img.onload = () => {
      const p = canonical(img);
      state.photo.canvas = p.canvas; state.photo.dataURL = p.dataURL; state.photo.result = null;
      const v = $("view"); v.width = p.canvas.width; v.height = p.canvas.height;
      v.getContext("2d").drawImage(p.canvas, 0, 0);
      $("results").innerHTML = ""; $("sceneBox").hidden = true; $("sceneOut").innerHTML = "";
      $("btnAnalyze").disabled = false;
      setMsg(`${img.naturalWidth}x${img.naturalHeight} → ${p.canvas.width}x${p.canvas.height} px`);
      $("photoMeta").textContent = `archivo: ${file.name}`;
      say("Imagen cargada lista para analizar");
    };
    img.onerror = () => setMsg("No se pudo decodificar la imagen.", true);
    img.src = e.target.result;
  };
  fr.onerror = () => setMsg("No se pudo leer el archivo.", true);
  fr.readAsDataURL(file);
}
function setMsg(t, err) { $("msg").textContent = t || ""; $("msg").className = "msg" + (err ? " is-error" : ""); }

/* ---------- overlay compartido ---------- */
function drawOverlay(ctx, w, h, persons, alerts) {
  const p = state.prefs;
  ctx.save();
  ctx.globalAlpha = p.opacity / 100;
  if (p.grid) {
    ctx.strokeStyle = "rgba(148,163,184,.55)"; ctx.lineWidth = 1;
    for (let i = 1; i < 3; i++) {
      ctx.beginPath(); ctx.moveTo(w * i / 3, 0); ctx.lineTo(w * i / 3, h); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, h * i / 3); ctx.lineTo(w, h * i / 3); ctx.stroke();
    }
  }
  (persons || []).forEach(per => {
    const [x1, y1, x2, y2] = per.bbox;
    const col = per.compliant ? COLOR_OK : COLOR_FAIL;
    if (p.halo) { ctx.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue("--halo").trim() || "rgba(0,0,0,.8)"; ctx.lineWidth = p.stroke + 3; ctx.strokeRect(x1, y1, x2 - x1, y2 - y1); }
    ctx.strokeStyle = col; ctx.lineWidth = p.stroke; ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    if (p.labels) {
      const txt = "P" + per.person_index + (per.compliant ? " cumple" : " falta " + esList(per.missing));
      ctx.font = `bold ${p.label}px system-ui, sans-serif`;
      const tw = ctx.measureText(txt).width, bh = p.label + 8;
      const by = Math.max(0, y1 - bh);
      ctx.fillStyle = col; ctx.fillRect(x1, by, tw + 12, bh);
      ctx.fillStyle = "#ffffff"; ctx.textBaseline = "middle";
      ctx.fillText(txt, x1 + 6, by + bh / 2);
    }
  });
  (alerts || []).forEach(a => {
    const [x1, y1, x2, y2] = a.bbox;
    ctx.strokeStyle = "#facc15"; ctx.lineWidth = p.stroke + 2; ctx.setLineDash([10, 6]);
    ctx.strokeRect(x1 - 4, y1 - 4, x2 - x1 + 8, y2 - y1 + 8); ctx.setLineDash([]);
  });
  ctx.restore();
}
function repaintPhoto() {
  if (!state.photo.canvas) return;
  const v = $("view"), ctx = v.getContext("2d");
  ctx.clearRect(0, 0, v.width, v.height);
  ctx.drawImage(state.photo.canvas, 0, 0);
  if (state.photo.result) drawOverlay(ctx, v.width, v.height, state.photo.result.persons, []);
}

/* ---------- CU3 foto ---------- */
async function analyzePhoto() {
  if (!state.photo.dataURL) return;
  $("btnAnalyze").disabled = true; setMsg("Analizando..."); $("results").innerHTML = ""; $("sceneBox").hidden = true;
  const t0 = now();
  try {
    const r = await fetch("/predict/frame", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ image: state.photo.dataURL }) });
    if (!r.ok) { const e = await r.json().catch(() => ({})); throw new Error(e.detail || "HTTP " + r.status); }
    const d = await r.json();
    state.photo.result = d; state.photo.ms = Math.round(now() - t0);
    repaintPhoto(); renderResults(d);
    $("photoMeta").textContent = `${d.metadata.width}x${d.metadata.height} px · ${state.photo.ms} ms · personas ${d.metadata.n_persons} · EPP sin asignar ${d.unassigned_epp}`;
    try { localStorage.setItem("vigia.lastVerdict", JSON.stringify({ d, t: Date.now() })); } catch (e) {}
    setMsg(""); say(`${d.metadata.n_persons} personas verificadas`);
    fetchHealth();
  } catch (e) { setMsg("Error: " + e.message, true); }
  finally { $("btnAnalyze").disabled = false; }
}
function renderResults(d) {
  const box = $("results");
  if (!d.persons.length) { box.innerHTML = ""; $("sceneBox").hidden = false; return; }
  box.innerHTML = d.persons.map((p, i) => `
    <article class="person ${p.compliant ? "" : "fail"}" style="animation-delay:${i * 60}ms">
      <div class="person-top">
        <span class="person-id">Persona ${p.person_index}</span>
        <span class="badge ${p.compliant ? "badge-ok" : "badge-fail"}">${p.compliant ? "Cumple" : "No cumple"}</span>
      </div>
      <dl>
        <dt>Porta</dt><dd title="${(p.present || []).join(", ")}">${p.present.length ? esList(p.present) : "ninguno"}</dd>
        <dt>Falta</dt><dd title="${(p.missing || []).join(", ")}">${p.missing.length ? esList(p.missing) : "ninguno"}</dd>
      </dl>
    </article>`).join("");
}
async function sceneFallback() {
  if (!state.photo.dataURL) return;
  $("btnScene").disabled = true; $("sceneOut").innerHTML = "<p class='note'>Consultando la CNN de escena...</p>";
  try {
    const r = await fetch("/predict/scene", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ image: state.photo.dataURL }) });
    const d = await r.json();
    let pairs = [];
    if (Array.isArray(d.probabilities)) pairs = CLASES.map((c, i) => [c, d.probabilities[i]]);
    else pairs = Object.entries(d.probabilities || {});
    $("sceneOut").innerHTML = pairs.map(([c, v]) => {
      const pct = Math.round((+v || 0) * 100);
      return `<div class="bar"><span title="${c}">${es(c)}</span><span class="bar-track"><i style="width:${pct}%"></i></span><u>${pct}%</u></div>`;
    }).join("") + "<p class='note'>Clasificacion de escena (MobileNetV2, U3). No sustituye el veredicto por persona.</p>";
  } catch (e) { $("sceneOut").innerHTML = `<p class="note">No se pudo consultar el respaldo: ${e.message}</p>`; }
  finally { $("btnScene").disabled = false; }
}

/* ---------- CU1 video ---------- */
async function listCams() {
  try {
    const devs = await navigator.mediaDevices.enumerateDevices();
    const cams = devs.filter(d => d.kind === "videoinput");
    $("camSelect").innerHTML = cams.length
      ? cams.map((c, i) => `<option value="${c.deviceId}">${c.label || "Camara " + (i + 1)}</option>`).join("")
      : "<option value=''>Sin camara detectada</option>";
  } catch (e) { $("camSelect").innerHTML = "<option value=''>Camara no disponible</option>"; }
}
function newSession(tag) { return `vigia-${tag}-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`; }
function stopVideo() {
  state.video.running = false;
  cancelAnimationFrame(state.video.raf); state.video.raf = 0;
  clearTimeout(state.video.timer); state.video.timer = 0;
  if (state.video.stream) { state.video.stream.getTracks().forEach(t => t.stop()); state.video.stream = null; }
  const el = state.video.el;
  if (el && el.tagName === "VIDEO") { try { el.pause(); } catch (e) {} if (el.srcObject) el.srcObject = null; }
  state.video.el = null; state.video.source = null; state.video.busy = false;
  $("btnCamStart").disabled = false; $("btnCamStop").disabled = true;
  $("vSource").textContent = "fuente: detenida";
}
function beginLoop(el, label) {
  stopVideo();
  state.video.el = el; state.video.source = label; state.video.running = true;
  state.video.session = newSession("cam"); state.video.frames = 0; state.video.alerts = 0; state.video.last = null;
  $("vStatSes").textContent = state.video.session;
  $("vStatFrames").textContent = "0"; $("vStatAlerts").textContent = "0"; $("vStatLat").textContent = "—";
  $("btnCamStart").disabled = true; $("btnCamStop").disabled = false;
  $("vSource").textContent = "fuente: " + label;
  const cv = $("vview");
  const w = el.videoWidth || el.naturalWidth || el.width || 640;
  const h = el.videoHeight || el.naturalHeight || el.height || 480;
  const s = Math.min(1, MAX_SIDE / Math.max(w, h));
  cv.width = Math.round(w * s); cv.height = Math.round(h * s);
  const ctx = cv.getContext("2d");
  const paint = () => {
    if (!state.video.running) return;
    ctx.save();
    if (state.prefs.mirror && label === "camara") { ctx.translate(cv.width, 0); ctx.scale(-1, 1); }
    try { ctx.drawImage(el, 0, 0, cv.width, cv.height); } catch (e) {}
    ctx.restore();
    if (state.video.last) {
      const sx = cv.width / (state.video.last.metadata?.width || cv.width);
      const sy = cv.height / (state.video.last.metadata?.height || cv.height);
      ctx.save(); ctx.scale(sx, sy);
      drawOverlay(ctx, state.video.last.metadata.width, state.video.last.metadata.height, state.video.last.persons, state.video.last.alerts);
      ctx.restore();
    }
    state.video.raf = requestAnimationFrame(paint);
  };
  paint();
  sampleLoop();
}
async function sampleLoop() {
  if (!state.video.running) return;
  if (!state.video.busy) {
    state.video.busy = true;
    try {
      const el = state.video.el, cv = $("vview");
      const tmp = document.createElement("canvas"); tmp.width = cv.width; tmp.height = cv.height;
      const tc = tmp.getContext("2d");
      if (state.prefs.mirror && state.video.source === "camara") { tc.translate(tmp.width, 0); tc.scale(-1, 1); }
      tc.drawImage(el, 0, 0, tmp.width, tmp.height);
      const payload = { image: tmp.toDataURL("image/jpeg", JPEG_Q), session_id: state.video.session, frame_id: state.video.frames };
      const t0 = now();
      const r = await fetch("/predict/frame", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (r.ok) {
        const d = await r.json();
        state.video.last = d; state.video.ms = Math.round(now() - t0); state.video.frames++;
        $("vStatFrames").textContent = state.video.frames;
        $("vStatLat").textContent = state.video.ms;
        (d.alerts || []).forEach(pushAlert);
      }
    } catch (e) { /* la camara sigue; el siguiente intento reintenta solo */ }
    finally { state.video.busy = false; }
  }
  if (state.video.running) state.video.timer = setTimeout(sampleLoop, state.prefs.interval);
}
function pushAlert(a) {
  state.video.alerts++; $("vStatAlerts").textContent = state.video.alerts;
  const feed = $("alertFeed");
  if (feed.querySelector(".empty")) feed.innerHTML = "";
  const el = document.createElement("div");
  el.className = "alert";
  el.innerHTML = `<div class="alert-i">!</div><div class="alert-b">
      <b>Falta ${esList(a.missing)}</b>
      <span>incidencia ${a.incident_id} · pista ${a.track_id} · cuadro ${a.frame} · ${new Date().toLocaleTimeString("es-MX", { hour12: false })}</span>
    </div>`;
  feed.prepend(el);
  beep(); say("Alerta confirmada: falta " + esList(a.missing));
  fetchHealth();
}
async function startCamera() {
  if (!navigator.mediaDevices?.getUserMedia) { toast("Este navegador no expone getUserMedia. Usa un video o la foto cargada."); return; }
  try {
    const id = $("camSelect").value;
    const stream = await navigator.mediaDevices.getUserMedia({ video: id ? { deviceId: { exact: id } } : { facingMode: "environment" }, audio: false });
    const v = $("cam"); v.srcObject = stream; await v.play();
    state.video.stream = stream;
    beginLoop(v, "camara"); listCams();
  } catch (e) { toast("No se pudo abrir la camara: " + e.name + ". Puedes usar un archivo de video."); }
}
function startVideoFile(file) {
  const v = $("cam");
  if (state.video.stream) { state.video.stream.getTracks().forEach(t => t.stop()); state.video.stream = null; }
  v.srcObject = null; v.src = URL.createObjectURL(file); v.loop = true; v.muted = true;
  v.onloadeddata = () => { v.play(); beginLoop(v, "archivo de video"); };
  v.onerror = () => toast("No se pudo decodificar el video.");
}
function startFromPhoto() {
  if (!state.photo.canvas) { toast("Primero carga una fotografia en la pestana Foto."); return; }
  const img = new Image();
  img.onload = () => beginLoop(img, "foto fija (plan B)");
  img.src = state.photo.dataURL;
}

/* ---------- CU2 historico ---------- */
function normIncident(it) {
  const id = it.id ?? it.incident_id ?? it.incidentId ?? null;
  let missing = it.missing ?? it.faltantes ?? [];
  if (typeof missing === "string") {
    try { missing = JSON.parse(missing); } catch (e) { missing = missing.split(/[;,]/).map(s => s.trim()).filter(Boolean); }
  }
  if (!Array.isArray(missing)) missing = [String(missing)];
  return {
    id, session: it.session_id ?? it.sesion ?? "—", track: it.track_id ?? it.pista ?? "—",
    frame: it.frame ?? it.cuadro ?? "—", ts: it.ts ?? it.created_at ?? it.timestamp ?? it.fecha ?? null,
    missing, raw: it
  };
}
async function loadHistory() {
  $("histLoading").hidden = false;
  try {
    const r = await fetch("/incidencias?limit=200", { cache: "no-store" });
    const d = await r.json();
    state.hist.items = (d.items || []).map(normIncident);
    fillHistFilters(); renderHistory();
  } catch (e) { toast("No se pudo cargar el historico: " + e.message); }
  finally { $("histLoading").hidden = true; }
}
function fillHistFilters() {
  const ses = [...new Set(state.hist.items.map(i => i.session))];
  const cur = $("histSession").value;
  $("histSession").innerHTML = "<option value=''>Todas las sesiones</option>" + ses.map(s => `<option value="${s}">${s}</option>`).join("");
  if (ses.includes(cur)) $("histSession").value = cur;
  const els = [...new Set(state.hist.items.flatMap(i => i.missing))];
  const curE = $("histElement").value;
  $("histElement").innerHTML = "<option value=''>Todos los elementos</option>" + els.map(e => `<option value="${e}">${es(e)}</option>`).join("");
  if (els.includes(curE)) $("histElement").value = curE;
}
function visibleIncidents() {
  const q = $("histSearch").value.trim().toLowerCase();
  const s = $("histSession").value, e = $("histElement").value, sort = $("histSort").value;
  let rows = state.hist.items.filter(i => !state.hist.hidden.has(i.id));
  if (s) rows = rows.filter(i => i.session === s);
  if (e) rows = rows.filter(i => i.missing.includes(e));
  if (q) rows = rows.filter(i => (i.missing.join(" ") + " " + i.session + " " + i.track + " " + i.id).toLowerCase().includes(q));
  const cmp = {
    id_desc: (a, b) => (b.id ?? 0) - (a.id ?? 0),
    id_asc: (a, b) => (a.id ?? 0) - (b.id ?? 0),
    missing: (a, b) => esList(a.missing).localeCompare(esList(b.missing)),
    session: (a, b) => String(a.session).localeCompare(String(b.session))
  }[sort];
  return rows.sort(cmp);
}
function renderHistory() {
  const rows = visibleIncidents();
  $("histCount").textContent = rows.length + " de " + state.hist.items.length;
  $("histEmpty").hidden = rows.length > 0;
  $("histBody").innerHTML = rows.map(i => `
    <tr data-id="${i.id}">
      <td class="col-check"><input type="checkbox" class="row-check" data-id="${i.id}" ${state.hist.selected.has(i.id) ? "checked" : ""} aria-label="Seleccionar ${i.id}"></td>
      <td class="mono">${i.id ?? "—"}</td>
      <td class="mono">${fmtTime(i.ts)}</td>
      <td class="mono">${i.session}</td>
      <td class="mono">${i.track}</td>
      <td class="mono">${i.frame}</td>
      <td>${i.missing.map(m => `<span class="tag" title="${m}">${es(m)}</span>`).join("") || "—"}</td>
      <td><button class="btn btn-ghost btn-open" data-id="${i.id}" type="button">Ver</button></td>
    </tr>`).join("");
  $("btnHistHide").disabled = state.hist.selected.size === 0;
}
function openDrawer(id) {
  const i = state.hist.items.find(x => String(x.id) === String(id));
  if (!i) return;
  $("drawerTitle").textContent = "Incidencia " + i.id;
  $("drawerImg").src = `/incidencias/${i.id}/evidencia`;
  $("drawerImg").alt = "Evidencia de la incidencia " + i.id;
  $("drawerBody").innerHTML = `<dl class="kv">
      <dt>Fecha</dt><dd>${fmtTime(i.ts)}</dd>
      <dt>Sesion</dt><dd class="mono">${i.session}</dd>
      <dt>Pista</dt><dd class="mono">${i.track}</dd>
      <dt>Cuadro</dt><dd class="mono">${i.frame}</dd>
      <dt>Falta</dt><dd>${i.missing.map(m => `<span class="tag" title="${m}">${es(m)}</span>`).join("") || "—"}</dd>
    </dl>
    <p class="note">Registro crudo del servidor (ontologia canonica):</p>
    <pre class="raw">${JSON.stringify(i.raw, null, 2).replace(/[<>&]/g, c => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;" }[c]))}</pre>
    <a class="btn btn-ghost" href="/incidencias/${i.id}/evidencia" download="incidencia_${i.id}.jpg">Descargar evidencia</a>`;
  $("drawer").hidden = false; $("drawerScrim").hidden = false;
  $("btnDrawerClose").focus();
}
function closeDrawer() { $("drawer").hidden = true; $("drawerScrim").hidden = true; }
function exportCsv() {
  const rows = visibleIncidents();
  const head = ["id", "fecha", "session_id", "track_id", "frame", "missing_canonico", "missing_es"];
  const esc = v => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const csv = [head.join(",")].concat(rows.map(i =>
    [i.id, fmtTime(i.ts), i.session, i.track, i.frame, i.missing.join("|"), esList(i.missing)].map(esc).join(","))).join("\r\n");
  download("incidencias_vigia.csv", "\uFEFF" + csv, "text/csv;charset=utf-8");
  toast(rows.length + " incidencias exportadas");
}
function hideSelected() {
  const ids = [...state.hist.selected];
  if (!ids.length) return;
  ids.forEach(id => state.hist.hidden.add(id));
  state.hist.selected.clear(); renderHistory();
  toast(ids.length + " incidencias ocultas de esta vista", () => {
    ids.forEach(id => state.hist.hidden.delete(id)); renderHistory(); toast("Seleccion restaurada");
  });
}

/* ---------- diagnostico V1-V7 ---------- */
function diagRow(c, exp, obs, ok) { state.diag.rows.push({ criterio: c, esperado: exp, observado: obs, estado: ok ? "PASS" : "FAIL" }); }
function renderDiag() {
  $("diagOut").innerHTML = state.diag.rows.map(r =>
    `<tr><td><b>${r.criterio}</b></td><td class="mono">${r.esperado}</td><td class="mono">${r.observado}</td>
     <td class="${r.estado === "PASS" ? "pass" : "fail-t"}">${r.estado}</td></tr>`).join("");
  $("diagWidth").textContent = `viewport ${document.documentElement.clientWidth} px`;
}
async function runDiag() {
  state.diag.rows = [];
  diagRow("V1 errores de consola", "0 desde la carga", String(state.diag.errors.length), state.diag.errors.length === 0);
  const h = await fetchHealth();
  diagRow("V1 pastilla /health", "build no nulo y rss numerico", h ? `${h.build} / ${h.rss_mb}` : "sin respuesta", !!h && !!h.build && typeof h.rss_mb === "number");
  const de = document.documentElement;
  diagRow("V5 sin scroll horizontal", "scrollWidth <= clientWidth", `${de.scrollWidth} <= ${de.clientWidth} @${de.clientWidth}px`, de.scrollWidth <= de.clientWidth);
  const hs = [...document.querySelectorAll("button,input,select")].filter(e => e.offsetParent !== null && e.type !== "checkbox" && e.type !== "range")
    .map(e => Math.round(e.getBoundingClientRect().height));
  const min = hs.length ? Math.min(...hs) : 0;
  diagRow("V5 objetivos tactiles", ">= 44 px", min + " px", min >= 44);
  const cs = getComputedStyle(document.body), surf = getComputedStyle(document.querySelector(".card"));
  const c1 = contrast(rgbToHex(cs.color), rgbToHex(surf.backgroundColor));
  diagRow("T1 contraste texto", ">= 4.5", c1.toFixed(2) + ":1", c1 >= 4.5);
  const c2 = contrast(COLOR_OK, rgbToHex(surf.backgroundColor)), c3 = contrast(COLOR_FAIL, rgbToHex(surf.backgroundColor));
  diagRow("T1 contraste veredicto", ">= 3.0 grafico", `verde ${c2.toFixed(2)} / rojo ${c3.toFixed(2)}`, c2 >= 3 && c3 >= 3);
  const fav = document.querySelector("link[rel='icon']");
  diagRow("V7 favicon inline", "data URI presente", fav ? fav.href.slice(0, 24) : "ausente", !!fav && fav.href.startsWith("data:"));
  diagRow("T2 tema persistido", "clave vigia.prefs", localStorage.getItem("vigia.prefs") ? "presente" : "ausente", !!localStorage.getItem("vigia.prefs"));
  renderDiag();
  $("diagNote").textContent = "Bateria ejecutada a " + new Date().toLocaleTimeString("es-MX", { hour12: false }) + ". Ajusta el viewport a 375 px y vuelve a ejecutar para el criterio V5 de la rubrica.";
}
async function runV6() {
  if (!state.photo.dataURL) { toast("Carga una fotografia primero; el control positivo requiere una imagen no compliant."); return; }
  $("btnDiagV6").disabled = true;
  const H = async () => (await fetch("/health", { cache: "no-store" })).json();
  const P = async b => (await fetch("/predict/frame", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) })).json();
  const run = newSession("v6");
  try {
    const h0 = await H();
    await P({ image: state.photo.dataURL }); await P({ image: state.photo.dataURL });
    const h1 = await H();
    const alerts = [];
    for (let i = 0; i < 3; i++) alerts.push((await P({ image: state.photo.dataURL, session_id: run, frame_id: i })).alerts.length);
    const h2 = await H();
    const emitted = alerts.reduce((a, b) => a + b, 0);
    state.diag.v6 = { run, navegador: navigator.userAgent, h0, h1, h2, alerts_por_cuadro: alerts };
    state.diag.rows = state.diag.rows.filter(r => !r.criterio.startsWith("V6"));
    diagRow("V6.1 sesiones sin cambio", `${h0.active_sessions}`, `${h1.active_sessions}`, h1.active_sessions === h0.active_sessions);
    diagRow("V6.1 incidencias sin cambio", `${h0.incidents_total}`, `${h1.incidents_total}`, h1.incidents_total === h0.incidents_total);
    diagRow("V6.1 mismo proceso (RSS)", "sube o se mantiene cargado", `${h0.rss_mb} → ${h1.rss_mb}`, h1.rss_mb >= h0.rss_mb - 5);
    diagRow("V6.2 control positivo", `+${emitted} incidencias, +1 sesion`, `+${h2.incidents_total - h1.incidents_total} / +${h2.active_sessions - h1.active_sessions}`,
      h2.incidents_total - h1.incidents_total === emitted && h2.active_sessions - h1.active_sessions === 1);
    diagRow("V6.2 flanco por cuadro", "segun k=3/n=5", JSON.stringify(alerts), emitted > 0 || (state.photo.result?.persons?.every(p => p.compliant) ?? false));
    renderDiag();
    $("diagNote").textContent = emitted === 0
      ? "Control sin alertas: la imagen cargada es compliant. Repite con una imagen no compliant para que el control positivo sea informativo."
      : "Bateria V6 completa. Exporta la evidencia para el cierre del bloque.";
  } catch (e) { toast("Fallo la bateria V6: " + e.message); }
  finally { $("btnDiagV6").disabled = false; }
}

/* ---------- pestanas ---------- */
function setTab(name) {
  state.tab = name;
  document.querySelectorAll(".tab").forEach(b => {
    const on = b.dataset.tab === name;
    b.classList.toggle("is-active", on); b.setAttribute("aria-selected", String(on));
  });
  document.querySelectorAll(".panel").forEach(p => {
    const on = p.id === "panel-" + name;
    p.classList.toggle("is-active", on); p.hidden = !on;
  });
  clearInterval(state.hist.auto); state.hist.auto = 0;
  if (name === "hist") { loadHistory(); if ($("histAuto").checked) state.hist.auto = setInterval(loadHistory, 10000); }
  if (name === "diag") { $("diagWidth").textContent = `viewport ${document.documentElement.clientWidth} px`; }
  if (name !== "video" && state.video.running) stopVideo();
}

/* ---------- arranque y eventos ---------- */
function bind() {
  window.addEventListener("error", e => state.diag.errors.push(String(e.message)));
  window.addEventListener("unhandledrejection", e => state.diag.errors.push(String(e.reason)));

  document.querySelectorAll(".tab").forEach(b => b.addEventListener("click", () => setTab(b.dataset.tab)));
  $("btnTheme").addEventListener("click", () => {
    const order = ["auto", "light", "dark"];
    state.prefs.theme = order[(order.indexOf(state.prefs.theme) + 1) % 3];
    applyTheme(); savePrefs(); repaintPhoto();
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (state.prefs.theme === "auto") { applyTheme(); repaintPhoto(); } });
  $("btnSound").addEventListener("click", () => {
    state.prefs.sound = !state.prefs.sound; savePrefs(); applyPrefsToUI();
    if (state.prefs.sound) beep();
    toast(state.prefs.sound ? "Alerta sonora activada" : "Alerta sonora silenciada");
  });

  const ranges = [["ctlStroke", "stroke", "ctlStrokeVal", v => v], ["ctlLabel", "label", "ctlLabelVal", v => v],
                  ["ctlOpacity", "opacity", "ctlOpacityVal", v => v], ["ctlZoom", "zoom", "ctlZoomVal", v => v],
                  ["ctlInterval", "interval", "ctlIntervalVal", v => (v / 1000).toFixed(1)]];
  ranges.forEach(([id, key, out, fmt]) => $(id).addEventListener("input", e => {
    state.prefs[key] = +e.target.value; $(out).textContent = fmt(+e.target.value);
    savePrefs(); if (key === "zoom") applyZoom(); else repaintPhoto();
  }));
  [["ctlGrid", "grid"], ["ctlLabels", "labels"], ["ctlHalo", "halo"], ["ctlMirror", "mirror"]].forEach(([id, key]) =>
    $(id).addEventListener("change", e => { state.prefs[key] = e.target.checked; savePrefs(); repaintPhoto(); }));
  $("ctlMotion").addEventListener("change", e => { state.prefs.motion = !e.target.checked; applyMotion(); savePrefs(); });
  $("btnResetView").addEventListener("click", () => {
    Object.assign(state.prefs, { stroke: 3, label: 14, opacity: 100, zoom: 100, grid: false, labels: true, halo: true, mirror: true, interval: 1200, motion: true });
    applyPrefsToUI(); applyMotion(); savePrefs(); repaintPhoto(); toast("Ajustes restablecidos");
  });
  $("btnExportPng").addEventListener("click", () => {
    const cv = state.tab === "video" ? $("vview") : $("view");
    if (!cv.width) { toast("No hay lienzo que exportar."); return; }
    cv.toBlob(b => download("vigia_overlay.png", b, "image/png"));
  });
  $("btnExportJson").addEventListener("click", () => {
    const payload = state.tab === "video" ? state.video.last : state.photo.result;
    if (!payload) { toast("Aun no hay resultado que exportar."); return; }
    download("vigia_resultado.json", JSON.stringify(payload, null, 2));
  });

  $("file").addEventListener("change", e => e.target.files[0] && loadFile(e.target.files[0]));
  $("drop").addEventListener("click", () => $("file").click());
  $("drop").addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("file").click(); } });
  ["dragenter", "dragover"].forEach(ev => $("drop").addEventListener(ev, e => { e.preventDefault(); $("drop").classList.add("is-over"); }));
  ["dragleave", "drop"].forEach(ev => $("drop").addEventListener(ev, e => { e.preventDefault(); $("drop").classList.remove("is-over"); }));
  $("drop").addEventListener("drop", e => { const f = e.dataTransfer.files[0]; if (f) loadFile(f); });
  window.addEventListener("paste", e => {
    const it = [...(e.clipboardData?.items || [])].find(i => i.type.startsWith("image/"));
    if (it) { loadFile(it.getAsFile()); setTab("foto"); }
  });
  $("btnAnalyze").addEventListener("click", analyzePhoto);
  $("btnScene").addEventListener("click", sceneFallback);

  $("btnCamStart").addEventListener("click", startCamera);
  $("btnCamStop").addEventListener("click", stopVideo);
  $("videoFile").addEventListener("change", e => e.target.files[0] && startVideoFile(e.target.files[0]));
  $("btnUseImage").addEventListener("click", startFromPhoto);
  $("btnClearAlerts").addEventListener("click", () => { $("alertFeed").innerHTML = "<p class='empty'>Sin alertas registradas en esta sesion.</p>"; });

  ["histSearch", "histSession", "histElement", "histSort"].forEach(id => $(id).addEventListener("input", renderHistory));
  $("btnHistRefresh").addEventListener("click", loadHistory);
  $("histAuto").addEventListener("change", e => {
    clearInterval(state.hist.auto);
    state.hist.auto = e.target.checked ? setInterval(loadHistory, 10000) : 0;
  });
  $("histSelectAll").addEventListener("change", e => {
    const rows = visibleIncidents();
    if (e.target.checked) rows.forEach(i => state.hist.selected.add(i.id)); else state.hist.selected.clear();
    renderHistory();
  });
  $("histBody").addEventListener("click", e => {
    const chk = e.target.closest(".row-check");
    if (chk) { const id = isNaN(+chk.dataset.id) ? chk.dataset.id : +chk.dataset.id; chk.checked ? state.hist.selected.add(id) : state.hist.selected.delete(id); $("btnHistHide").disabled = state.hist.selected.size === 0; return; }
    const open = e.target.closest(".btn-open");
    const tr = e.target.closest("tr");
    if (open) { openDrawer(open.dataset.id); return; }
    if (tr) openDrawer(tr.dataset.id);
  });
  $("btnHistExport").addEventListener("click", exportCsv);
  $("btnHistHide").addEventListener("click", hideSelected);
  $("btnDrawerClose").addEventListener("click", closeDrawer);
  $("drawerScrim").addEventListener("click", closeDrawer);
  $("btnUndo").addEventListener("click", () => { if (state.hist.undo) state.hist.undo(); });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeDrawer();
    if (e.target.matches("input,select,textarea")) return;
    const map = { "1": "foto", "2": "video", "3": "hist", "4": "diag" };
    if (map[e.key]) setTab(map[e.key]);
  });

  $("btnDiagRun").addEventListener("click", runDiag);
  $("btnDiagV6").addEventListener("click", runV6);
  $("btnDiagExport").addEventListener("click", () => download("evidencia_f4.json", JSON.stringify({
    generado: new Date().toISOString(), build: state.health?.build, navegador: navigator.userAgent,
    viewport: document.documentElement.clientWidth, criterios: state.diag.rows, v6: state.diag.v6,
    foto: state.photo.result, video: { sesion: state.video.session, cuadros: state.video.frames, alertas: state.video.alerts, ms: state.video.ms }
  }, null, 2)));

  window.addEventListener("resize", () => { if (state.tab === "diag") $("diagWidth").textContent = `viewport ${document.documentElement.clientWidth} px`; });
  window.addEventListener("beforeunload", stopVideo);
}

loadPrefs(); applyTheme(); applyMotion(); applyPrefsToUI(); bind(); listCams(); fetchHealth();
setInterval(fetchHealth, 30000);
setTab("foto");