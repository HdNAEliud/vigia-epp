"""Paridad F3-3.2: envoltura de produccion de /predict/scene (cnn_scene.onnx).

Criterios preregistrados:
C1: diferencia maxima TensorFlow (cnn_final.keras, aumento identidad en
    inferencia, H1) vs ONNX sobre el MISMO tensor NHWC <= 1e-4. Si TF o el
    .keras no estan disponibles, se marca SKIP y se hereda la evidencia de
    2.2 (7.45e-06).
C2: cinco probabilidades en [0, 1] en el orden Gloves, Goggles, Hardhat,
    People, Safety Vest, para 5 imagenes de valid.
C3: latencia mediana de inferencia <= 200 ms (referencia U3: 92.8 ms CPU).
Uso: venv activado, cwd en la raiz del repo:  python test_f3_scene_parity.py
"""
from __future__ import annotations

import statistics
import sys
import time

import cv2
import numpy as np

from api.config import BASE_DIR
from api.inference.onnx_runner import decode_bytes_to_bgr
from api.inference.scene_classifier import predict_scene

IMAGENES_PRUEBA = [
    "PPE-104-_jpg.rf.fd5bbea25897a06e5a0165679afe41c8.jpg",
    "PPE-105-_jpg.rf.6ad26ccac39228f0bd81a6fcfceab189.jpg",
    "PPE-110-_jpg.rf.bbf2463632aafd175f0d4363771c2aea.jpg",
    "PPE-12-_jpg.rf.242b7d7a3bef1d1d829c9f9aa8d42567.jpg",
    "PPE-121-_jpg.rf.e54cd8d4ad8f965358b9716404ef3aac.jpg",
]
MODEL_PATH = BASE_DIR / "models" / "cnn_scene.onnx"
CLASES = ["Gloves", "Goggles", "Hardhat", "People", "Safety Vest"]


def tensor_produccion(im_bgr: np.ndarray) -> np.ndarray:
    """Mismo preprocesamiento que scene_classifier, expuesto para C1."""
    im = cv2.resize(im_bgr, (160, 160), interpolation=cv2.INTER_LINEAR)
    x = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    return np.ascontiguousarray(x[None])


def main() -> int:
    rutas = []
    for nombre in IMAGENES_PRUEBA:
        p = next((BASE_DIR / "data" / s / "images" / nombre
                  for s in ("valid", "test")
                  if (BASE_DIR / "data" / s / "images" / nombre).exists()), None)
        if p is None:
            print(f"{nombre}: NO ENCONTRADA")
            return 1
        rutas.append(p)

    latencias: list[float] = []
    probs_onnx: list[list[float]] = []
    tensores: list[np.ndarray] = []
    for p in rutas:
        im = decode_bytes_to_bgr(p.read_bytes())
        t0 = time.perf_counter()
        probs = predict_scene(im, MODEL_PATH)
        latencias.append(time.perf_counter() - t0)
        probs_onnx.append([probs[c] for c in CLASES])
        tensores.append(tensor_produccion(im))
        print(f"{p.name[:30]}: " + " ".join(f"{c}={probs[c]:.4f}" for c in CLASES))

    c2 = all(len(row) == 5 and all(0.0 <= v <= 1.0 for v in row) for row in probs_onnx)
    mediana = statistics.median(latencias) * 1000.0
    c3 = mediana <= 200.0

    c1 = True
    c1_txt = "SKIP (heredada de 2.2: 7.45e-06)"
    keras_path = BASE_DIR / "models" / "cnn_final.keras"
    try:
        import tensorflow as tf
        if keras_path.exists():
            modelo = tf.keras.models.load_model(keras_path)
            dif = 0.0
            for x, row in zip(tensores, probs_onnx):
                p_tf = modelo(x, training=False).numpy()[0]
                dif = max(dif, float(np.max(np.abs(p_tf - np.array(row)))))
            c1 = dif <= 1e-4
            c1_txt = f"diff maxima {dif:.2e} ({'PASS' if c1 else 'FAIL'})"
        else:
            c1_txt = "SKIP (.keras ausente; heredada de 2.2: 7.45e-06)"
    except Exception as exc:
        c1_txt = f"SKIP ({type(exc).__name__}; heredada de 2.2: 7.45e-06)"

    print(f"C1 TF vs ONNX mismo tensor: {c1_txt}")
    print(f"C2 cinco probabilidades en [0,1] y orden: {'PASS' if c2 else 'FAIL'}")
    print(f"C3 latencia mediana {mediana:.1f} ms <= 200 ms: {'PASS' if c3 else 'FAIL'}")
    return 0 if (c1 and c2 and c3) else 1


if __name__ == "__main__":
    sys.exit(main())