"""Punto de entrada de la API de VigIA EPP.

F1: esqueleto con /health y montaje del frontend estatico.
F3-3.1: /predict/frame (dos etapas ONNX + asociacion geometrica, D5/D11/D12/D13).
F3-3.2: /predict/scene con cnn_scene.onnx (D2).
F3-3.5: /predict/frame con session_id opcional (tracker + histeresis D3),
         /incidencias y /incidencias/{id}/evidencia (SQLite D6, RF4).
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from api.config import BASE_DIR, BUILD_TAG, DIR_WEB, VERSION_API
from api.inference.onnx_runner import decode_base64_to_bgr
from api.inference.pipeline import analyze_image
from api.inference.scene_classifier import predict_scene
from api.inference.sessions import active_sessions, encode_jpeg, get_or_create
from api.store import incidents as incidents_store

app = FastAPI(
    title="VigIA EPP API",
    description="Verificacion de equipo de proteccion personal en obras de construccion.",
    version=VERSION_API,
)

incidents_store.init()


class FrameRequest(BaseModel):
    image: str = Field(..., description="JPEG/PNG en base64")
    frame_id: int | None = None
    session_id: str | None = None


class SceneRequest(BaseModel):
    image: str = Field(..., description="JPEG/PNG en base64")


@app.get("/health")
def health() -> dict:
    """Vigencia del servicio, tag de build, RSS del contenedor y sesiones."""
    rss_mb = None
    try:
        with open("/proc/self/status", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    rss_mb = round(int(line.split()[1]) / 1024.0, 1)
                    break
    except OSError:
        rss_mb = None
    return {
        "estado": "ok",
        "servicio": "vigia-epp-api",
        "version": VERSION_API,
        "build": BUILD_TAG,
        "rss_mb": rss_mb,
        "active_sessions": active_sessions(),
        "incidents_total": incidents_store.count_incidents(),
    }


@app.post("/predict/frame")
def predict_frame(req: FrameRequest) -> dict[str, Any]:
    try:
        im = decode_base64_to_bgr(req.image)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"imagen base64 invalida: {exc}") from exc

    result = analyze_image(im)
    persons = [
        {
            "person_index": v.person_index,
            "bbox": [round(c, 2) for c in v.box],
            "present": v.present,
            "missing": v.missing,
            "compliant": v.compliant,
            "epp_indices": v.epp_indices,
        }
        for v in result.verdicts
    ]
    alerts: list[dict[str, Any]] = []
    if req.session_id:
        tracker = get_or_create(req.session_id)
        frame = req.frame_id if req.frame_id is not None else 0
        events = tracker.update(result.verdicts, frame)
        evidence = encode_jpeg(im) if events else b""
        for ev in events:
            iid = incidents_store.insert_incident(
                session_id=req.session_id, track_id=ev.track_id, frame=ev.frame,
                missing=ev.missing, bbox=list(ev.box), evidence=evidence)
            alerts.append({
                "incident_id": iid,
                "track_id": ev.track_id,
                "frame": ev.frame,
                "missing": ev.missing,
                "bbox": [round(c, 2) for c in ev.box],
            })
    return {
        "frame_id": req.frame_id,
        "session_id": req.session_id,
        "persons": persons,
        "alerts": alerts,
        "unassigned_epp": len(result.unassigned_epp),
        "metadata": {
            "width": im.shape[1], "height": im.shape[0],
            "n_persons": len(result.verdicts),
        },
    }


@app.post("/predict/scene")
def predict_scene_endpoint(req: SceneRequest) -> dict[str, Any]:
    try:
        im = decode_base64_to_bgr(req.image)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"imagen base64 invalida: {exc}") from exc
    probs = predict_scene(im, BASE_DIR / "models" / "cnn_scene.onnx")
    return {
        "probabilities": probs,
        "metadata": {"width": im.shape[1], "height": im.shape[0],
                     "model": "cnn_scene.onnx (MobileNetV2 U3, D2)"},
    }


@app.get("/incidencias")
def list_incidencias(session_id: str | None = None, limit: int = 100) -> dict:
    return {"items": incidents_store.list_incidents(session_id, limit),
            "total": incidents_store.count_incidents()}


@app.get("/incidencias/{incident_id}/evidencia")
def get_evidencia(incident_id: int) -> Response:
    row = incidents_store.get_incident(incident_id)
    if row is None:
        raise HTTPException(status_code=404, detail="incidencia no encontrada")
    return Response(content=row["evidence_jpeg"], media_type="image/jpeg",
                    headers={"Content-Disposition": f"inline; filename=incident_{incident_id}.jpg"})


if DIR_WEB.exists():
    app.mount("/", StaticFiles(directory=DIR_WEB, html=True), name="web")