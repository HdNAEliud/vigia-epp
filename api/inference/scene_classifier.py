"""Clasificador de escena con cnn_scene.onnx (MobileNetV2 U3, D2).

Modelo de respaldo: cuando la etapa persona no detecta personas, este
clasificador indica presencia de EPP a nivel de imagen completa.
Contrato de entrada: NHWC [1, 160, 160, 3] float32 en [0, 255]. La
normalizacion Rescaling(1/127.5, offset=-1) vive dentro del grafo ONNX
(H1/H5), por lo que solo se requiere resize + BGR->RGB + float32 + batch.
Salida: output_0 [1, 5] sigmoide, orden Gloves, Goggles, Hardhat, People,
Safety Vest (models/config_despliegue.json).
"""
from __future__ import annotations

import threading
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

_IMG_SZ = 160
_LOCK = threading.Lock()
_SESSION: ort.InferenceSession | None = None


def _load_session(model_path: Path) -> ort.InferenceSession:
    global _SESSION
    if _SESSION is None:
        with _LOCK:
            if _SESSION is None:
                opts = ort.SessionOptions()
                opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
                opts.intra_op_num_threads = 1
                opts.inter_op_num_threads = 1
                opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
                _SESSION = ort.InferenceSession(
                    str(model_path), sess_options=opts, providers=["CPUExecutionProvider"])
    return _SESSION


def predict_scene(im_bgr: np.ndarray, model_path: Path) -> dict[str, float]:
    """Clasifica escena completa en 5 clases (multi-etiqueta sigmoide)."""
    session = _load_session(model_path)
    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name

    im_resized = cv2.resize(im_bgr, (_IMG_SZ, _IMG_SZ), interpolation=cv2.INTER_LINEAR)
    x = cv2.cvtColor(im_resized, cv2.COLOR_BGR2RGB).astype(np.float32)
    x = np.ascontiguousarray(x[None])  # NHWC [1, 160, 160, 3], nativo de TensorFlow

    output = session.run([output_name], {input_name: x})[0]
    probs = output[0].tolist()

    return {
        "Gloves": probs[0],
        "Goggles": probs[1],
        "Hardhat": probs[2],
        "People": probs[3],
        "Safety Vest": probs[4],
    }