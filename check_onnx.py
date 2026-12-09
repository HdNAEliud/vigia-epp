"""Verificacion numerica de models/cnn_scene.onnx contra la CNN de U3.

Ejecutar: python check_onnx.py
Esperado: diferencia maxima TF vs ONNX menor a 1e-4 sobre las mismas
entrancias, y formas de entrada/salida impresas para documentacion.
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import numpy as np
import onnxruntime as ort
import tensorflow as tf

RUTA_KERAS = "models/cnn_final.keras"
RUTA_ONNX = "models/cnn_scene.onnx"
IMG_SIZE = 160


def main() -> int:
    if not os.path.exists(RUTA_ONNX):
        print(f"Falta {RUTA_ONNX}: corre primero la conversion tf2onnx [PENDIENTE]")
        return 1

    tam_mb = os.path.getsize(RUTA_ONNX) / (1024 * 1024)
    print(f"ONNX en disco: {tam_mb:.2f} MB")

    sesion = ort.InferenceSession(RUTA_ONNX, providers=["CPUExecutionProvider"])
    for ent in sesion.get_inputs():
        print(f"Entrada ONNX: {ent.name} {ent.shape}")
    for sal in sesion.get_outputs():
        print(f"Salida ONNX: {sal.name} {sal.shape}")

    modelo = tf.keras.models.load_model(RUTA_KERAS)
    rng = np.random.default_rng(42)
    lote = rng.standard_normal((8, IMG_SIZE, IMG_SIZE, 3)).astype(np.float32)

    salida_tf = modelo.predict(lote, verbose=0)
    salida_onnx = sesion.run(None, {sesion.get_inputs()[0].name: lote})[0]

    diff = float(np.max(np.abs(salida_tf - salida_onnx)))
    print(f"Diferencia maxima TF vs ONNX: {diff:.2e}")

    if diff < 1e-4:
        print("Verificacion numerica: OK")
        return 0
    print("Verificacion numerica: REVISAR (diferencia mayor a 1e-4)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())