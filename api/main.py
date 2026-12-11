"""Punto de entrada de la API de VigIA EPP.

F1: esqueleto con /health y montaje del frontend estatico.
F3-3.1: endpoint /predict/frame con postproceso ONNX puro (D5), dos etapas
(D11), asociacion geometrica (2.4b) y preprocesamiento cv2 (D13), umbrales D12.
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from api.config import DIR_WEB, VERSION_API
from api.inference.onnx_runner import decode_base64_to_bgr
from api.inference.pipeline import analyze_image

app = FastAPI(
    title="VigIA EPP API",
    description="Verificacion de equipo de proteccion personal en obras de construccion.",
    version=VERSION_API,
)


class FrameRequest(BaseModel):
    """Solicitud de /predict/frame: imagen en base64 (con o sin prefijo data:)."""

    image: str = Field(..., description="JPEG/PNG en base64")
    frame_id: int | None = None


@app.get("/health")
def health() -> dict:
    """Vigencia del servicio para monitoreo y para despertar el Space."""
    return {"estado": "ok", "servicio": "vigia-epp-api", "version": VERSION_API}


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


# El montaje va al final: las rutas declaradas antes toman prioridad.
if DIR_WEB.exists():
    app.mount("/", StaticFiles(directory=DIR_WEB, html=True), name="web")