"""Punto de entrada de la API de VigIA EPP.

F1: esqueleto con /health y montaje del frontend estatico.
Los endpoints de inferencia se agregan en bloques siguientes.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from api.config import DIR_WEB, VERSION_API

app = FastAPI(
    title="VigIA EPP API",
    description="Verificacion de equipo de proteccion personal en obras de construccion.",
    version=VERSION_API,
)


@app.get("/health")
def health() -> dict:
    """Vigencia del servicio para monitoreo y para despertar el Space."""
    return {"estado": "ok", "servicio": "vigia-epp-api", "version": VERSION_API}


# El montaje va al final: las rutas declaradas antes (/health, /docs) toman prioridad.
if DIR_WEB.exists():
    app.mount("/", StaticFiles(directory=DIR_WEB, html=True), name="web")