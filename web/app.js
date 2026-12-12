// VigIA EPP - frontend vanilla (D4). F4-4.1: vista foto (CU3), stateless.
// Una imagen canonica procesada (<=1280 px lado mayor, JPEG q=0.9) alimenta el
// POST y el overlay, garantizando que las cajas coinciden con el tensor enviado.
"use strict";

const MAX_SIDE = 1280;
const JPEG_QUALITY = 0.9;
const COLOR_OK = "#16a34a";
const COLOR_FAIL = "#dc2626";

const $ = (id) => document.getElementById(id);
const fileInput = $("file");
const analyzeBtn = $("analyze");
const msgEl = $("msg");
const view = $("view");
const resultsEl = $("results");
const statusEl = $("status");

let processedDataURL = null; // data URL lista para POST y para dibujar

function setMsg(text, isError) {
  msgEl.textContent = text || "";
  msgEl.className = "text-sm " + (isError ? "text-red-700 font-semibold" : "text-slate-600");
}

// Escala la imagen al lado mayor <= MAX_SIDE y la devuelve como canvas + data URL JPEG.
function procesarImagen(img) {
  const scale = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth, img.naturalHeight));
  const w = Math.round(img.naturalWidth * scale);
  const h = Math.round(img.naturalHeight * scale);
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  c.getContext("2d").drawImage(img, 0, 0, w, h);
  return { canvas: c, dataURL: c.toDataURL("image/jpeg", JPEG_QUALITY) };
}

function onFileChange() {
  resultsEl.innerHTML = "";
  processedDataURL = null;
  analyzeBtn.disabled = true;
  const file = fileInput.files && fileInput.files[0];
  if (!file) { setMsg("", false); return; }
  setMsg("Cargando imagen...", false);
  const reader = new FileReader();
  reader.onload = (e) => {
    const img = new Image();
    img.onload = () => {
      const proc = procesarImagen(img);
      // El canvas de visualizacion es el procesado: mismas coords que el POST.
      view.width = proc.canvas.width;
      view.height = proc.canvas.height;
      view.getContext("2d").drawImage(proc.canvas, 0, 0);
      processedDataURL = proc.dataURL;
      analyzeBtn.disabled = false;
      setMsg(`${img.naturalWidth}x${img.naturalHeight} -> ${proc.canvas.width}x${proc.canvas.height} px`, false);
    };
    img.onerror = () => setMsg("No se pudo decodificar la imagen.", true);
    img.src = e.target.result;
  };
  reader.onerror = () => setMsg("No se pudo leer el archivo.", true);
  reader.readAsDataURL(file);
}

async function analyze() {
  if (!processedDataURL) return;
  analyzeBtn.disabled = true;
  setMsg("Analizando...", false);
  resultsEl.innerHTML = "";
  try {
    const resp = await fetch("/predict/frame", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: processedDataURL }),
    });
    if (!resp.ok) {
      const err = await resp.json().catch(() => ({}));
      throw new Error(err.detail || ("HTTP " + resp.status));
    }
    const data = await resp.json();
    drawBoxes(data.persons);
    renderResults(data);
    setMsg("", false);
  } catch (err) {
    setMsg("Error: " + err.message, true);
  } finally {
    analyzeBtn.disabled = false;
  }
}

function drawBoxes(persons) {
  const ctx = view.getContext("2d");
  // Redibujar desde el data URL garante un lienzo limpio antes de las cajas.
  const bg = new Image();
  bg.onload = () => {
    ctx.clearRect(0, 0, view.width, view.height);
    ctx.drawImage(bg, 0, 0);
    for (const p of persons) {
      const [x1, y1, x2, y2] = p.bbox;
      const color = p.compliant ? COLOR_OK : COLOR_FAIL;
      ctx.lineWidth = 3;
      ctx.strokeStyle = color;
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
      const label = "P" + p.person_index + (p.compliant ? " cumple" : " falta " + p.missing.join(","));
      ctx.font = "bold 14px system-ui, sans-serif";
      const tw = ctx.measureText(label).width;
      ctx.fillStyle = color;
      ctx.fillRect(x1, Math.max(0, y1 - 20), tw + 10, 20);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(label, x1 + 5, Math.max(14, y1 - 5));
    }
  };
  bg.src = processedDataURL;
}

function renderResults(data) {
  if (!data.persons.length) {
    resultsEl.innerHTML = '<div class="bg-amber-100 border border-amber-300 text-amber-900 rounded p-3 text-sm">' +
      "Sin personas detectadas. La verificacion por persona requiere al menos un trabajador en cuadro.</div>";
    return;
  }
  const rows = data.persons.map((p) => {
    const color = p.compliant ? COLOR_OK : COLOR_FAIL;
    const chip = p.compliant ? "Cumple" : "No cumple";
    const faltan = p.missing.length ? p.missing.join(", ") : "ninguno";
    const tiene = p.present.length ? p.present.join(", ") : "ninguno";
    return (
      '<div class="bg-white rounded-lg shadow p-3 border-l-4" style="border-color:' + color + '">' +
        '<div class="flex items-center justify-between gap-2">' +
          '<span class="font-bold" style="color:' + color + '">Persona ' + p.person_index + '</span>' +
          '<span class="text-sm font-semibold px-2 py-0.5 rounded text-white" style="background:' + color + '">' + chip + '</span>' +
        '</div>' +
        '<div class="text-sm mt-1"><span class="font-semibold">Porta:</span> ' + tiene + '</div>' +
        '<div class="text-sm"><span class="font-semibold">Falta:</span> ' + faltan + '</div>' +
      '</div>'
    );
  });
  resultsEl.innerHTML = rows.join("");
}

async function fetchHealth() {
  try {
    const r = await fetch("/health");
    const h = await r.json();
    statusEl.textContent = "build " + (h.build || "?") + " | rss " + (h.rss_mb != null ? h.rss_mb + " MB" : "n/d") +
      " | incidencias " + (h.incidents_total != null ? h.incidents_total : "n/d");
    statusEl.className = "text-xs font-mono bg-slate-800 text-emerald-300 rounded px-2 py-1";
  } catch (err) {
    statusEl.textContent = "estado no disponible";
    statusEl.className = "text-xs font-mono bg-slate-800 text-red-300 rounded px-2 py-1";
  }
}

fileInput.addEventListener("change", onFileChange);
analyzeBtn.addEventListener("click", analyze);
document.addEventListener("DOMContentLoaded", fetchHealth);