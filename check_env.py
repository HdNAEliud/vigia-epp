"""Verificacion del bloque 0.2: entorno y modelo de U3.

Ejecutar: python check_env.py
Esperado: versiones impresas y, si existe models/cnn_final.keras,
carga exitosa con forma de salida (None, 5).
"""
import json
import os
import sys
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"  # silencia avisos informativos de TensorFlow y oneDNN

import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "cnn_final.keras"
CONFIG_PATH = ROOT / "models" / "config_despliegue.json"


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"NumPy: {np.__version__}")

    try:
        import tensorflow as tf
        print(f"TensorFlow: {tf.__version__}")
    except ImportError:
        print("TensorFlow: no instalado [PENDIENTE]")
        return 1

    try:
        import fastapi
        import onnxruntime
        import PIL
        import uvicorn
        print(f"FastAPI: {fastapi.__version__}")
        print(f"Uvicorn: {uvicorn.__version__}")
        print(f"Pillow: {PIL.__version__}")
        print(f"ONNX Runtime: {onnxruntime.__version__}")
    except ImportError as exc:
        print(f"Falta dependencia: {exc}")
        return 1

    if not MODEL_PATH.exists():
        print(f"Modelo U3: no encontrado en {MODEL_PATH} [PENDIENTE]")
        return 0

    model = tf.keras.models.load_model(MODEL_PATH)
    print(f"Modelo U3: cargado. Forma de salida: {model.output_shape}")

    if CONFIG_PATH.exists():
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        print(f"Config U3: claves {sorted(config.keys())}")
    else:
        print("Config U3: no encontrado [PENDIENTE]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
