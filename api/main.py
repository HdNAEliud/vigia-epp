"""Punto de entrada de la API de VigIA EPP.

F1: esqueleto con /health y montaje del frontend estatico.
F3-3.1: /predict/frame (dos etapas ONNX + asociacion geometrica, D5/D11/D12/D13).
F3-3.2: /predict/scene (cnn_scene.onnx como clasificador de respaldo, D2).
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from api.config import BASE_DIR, DIR_WEB, VERSION_API
from api.inference.onnx_runner import decode_base64_to_bgr
from api.inference.pipeline import analyze_image
from api.inference.scene_classifier import predict_scene
from api.config import BASE_DIR, BUILD_TAG, DIR_WEB, VERSION_API

app = FastAPI(
    title="VigIA EPP API",
    description="Verificacion de equipo de proteccion personal en obras de construccion.",
    version=VERSION_API,
)


class FrameRequest(BaseModel):
    """Solicitud de /predict/frame: imagen en base64 (con o sin prefijo data:)."""

    image: str = Field(..., description="JPEG/PNG en base64")
    frame_id: int | None = None


class SceneRequest(BaseModel):
    """Solicitud de /predict/scene: imagen en base64 (con o sin prefijo data:)."""

    image: str = Field(..., description="JPEG/PNG en base64")


@app.get("/health")
def health() -> dict:
    """Vigencia del servicio, tag de build y RSS del contenedor (H15)."""
    rss_mb = None
    try:
        with open("/proc/self/status", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    rss_mb = round(int(line.split()[1]) / 1024.0, 1)  # kB -> MiB
                    break
    except OSError:
        rss_mb = None  # Windows local: no existe /proc
    return {
        "estado": "ok",
        "servicio": "vigia-epp-api",
        "version": VERSION_API,
        "build": BUILD_TAG,
        "rss_mb": rss_mb,
    }


@app.post("/predict/frame")
def predict_frame(req: FrameRequest) -> dict[str, Any]:
    """Detecta personas y EPP, asocia y emite veredicto RF2 por persona."""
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
    return {
        "frame_id": req.frame_id,
        "persons": persons,
        "unassigned_epp": len(result.unassigned_epp),
        "metadata": {
            "width": im.shape[1],
            "height": im.shape[0],
            "n_persons": len(result.verdicts),
        },
    }


@app.post("/predict/scene")
def predict_scene_endpoint(req: SceneRequest) -> dict[str, Any]:
    """Clasifica la escena completa (respaldo D2 cuando no hay personas)."""
    try:
        im = decode_base64_to_bgr(req.image)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"imagen base64 invalida: {exc}") from exc

    probs = predict_scene(im, BASE_DIR / "models" / "cnn_scene.onnx")
    return {
        "probabilities": probs,
        "metadata": {
            "width": im.shape[1],
            "height": im.shape[0],
            "model": "cnn_scene.onnx (MobileNetV2 U3, D2)",
        },
    }


# El montaje va al final: las rutas declaradas antes toman prioridad.
if DIR_WEB.exists():
    app.mount("/", StaticFiles(directory=DIR_WEB, html=True), name="web")