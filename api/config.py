"""Configuracion central de la API de VigIA EPP.

Concentra rutas de artefactos y parametros de despliegue para evitar
valores magicos dispersos en endpoints y modulos de inferencia.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE_DIR = RAIZ  # Alias para compatibilidad con F3

MODELO_CNN = RAIZ / "models" / "cnn_final.keras"
CONFIG_CNN = RAIZ / "models" / "config_despliegue.json"
MODELO_YOLO = RAIZ / "models" / "yolo_epp.onnx"  # existe a partir de F2
DIR_WEB = RAIZ / "web"

# Hugging Face Spaces fija 7860; en local puede sobrescribirse con PORT.
PUERTO = int(os.environ.get("PORT", "7860"))
VERSION_API = "0.1.0"

# Tag de despliegue: se sube en cada push de cierre para detectar builds estancados.
BUILD_TAG = "f3-perf-1"