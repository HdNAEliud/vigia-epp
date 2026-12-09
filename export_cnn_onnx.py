"""Exportacion de la CNN de U3 a un SavedModel de solo inferencia (F2, bloque 2.2).

El SavedModel intermedio se escribe en el directorio temporal del sistema, fuera
del repo: TensorFlow 2.21 en Windows fallo con FailedPreconditionError al crear
directorios anidados dentro de la ruta del proyecto (ruta relativa bajo OneDrive).
El unico artefacto que vive en el repo es el ONNX final.

Ejecutar: python export_cnn_onnx.py
Imprime la ruta del SavedModel y el comando de conversion siguiente.
"""
import os
import shutil
import tempfile

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import numpy as np
import tensorflow as tf

RUTA_KERAS = "models/cnn_final.keras"
RUTA_EXPORT = os.path.join(tempfile.gettempdir(), "vigia_saved_inferencia")
IMG_SIZE = 160


def main() -> int:
    modelo = tf.keras.models.load_model(RUTA_KERAS)

    capas_utiles = [c for c in modelo.layers if "aumento" not in c.name]
    podadas = [c.name for c in modelo.layers if c not in capas_utiles]
    print(f"Capas podadas por ser exclusivas de entrenamiento: {podadas}")

    inferencia = tf.keras.Sequential(capas_utiles)

    rng = np.random.default_rng(42)
    lote = rng.standard_normal((8, IMG_SIZE, IMG_SIZE, 3)).astype(np.float32)
    diff = float(np.max(np.abs(modelo.predict(lote, verbose=0) - inferencia.predict(lote, verbose=0))))
    print(f"Diferencia maxima original vs podado: {diff:.2e}")
    if diff > 1e-6:
        print("ERROR: la poda cambio las predicciones; no exportar")
        return 1

    if os.path.exists(RUTA_EXPORT):
        shutil.rmtree(RUTA_EXPORT)
    inferencia.export(RUTA_EXPORT)

    print(f"SavedModel de solo inferencia en: {RUTA_EXPORT}")
    print("Siguiente paso:")
    print(f'  python -m tf2onnx.convert --saved-model "{RUTA_EXPORT}" --output models/cnn_scene.onnx --opset 17')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())