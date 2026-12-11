"""Pipeline de dos etapas persona -> EPP -> veredicto RF2 (F3-3.1, D13).

Entrada: arreglo BGR uint8 (decodificado con OpenCV, nunca ruta de archivo).
Las sesiones ONNX se cargan una sola vez (perezoso, con candado) para no
penalizar el arranque del contenedor en Render.
"""
from __future__ import annotations

import json
import threading

import numpy as np

from api.config import BASE_DIR
from api.inference.onnx_runner import OnnxDetector
from api.logic.association import AssociationResult, Detection, associate

# Indice de la clase "People" en yolo_epp.onnx: excluida de veredictos (H13);
# con umbrales por clase ya no pasa el filtro, el indice es defensa doble.
PEOPLE_INDEX = 3

_LOCK = threading.Lock()
_STATE: tuple[OnnxDetector, OnnxDetector] | None = None


def _load() -> tuple[OnnxDetector, OnnxDetector]:
    global _STATE
    if _STATE is None:
        with _LOCK:
            if _STATE is None:
                yolo_cfg = json.loads(
                    (BASE_DIR / "models" / "yolo_config.json").read_text(encoding="utf-8"))
                person_cfg = json.loads(
                    (BASE_DIR / "models" / "person_config.json").read_text(encoding="utf-8"))
                uy = yolo_cfg["umbrales_produccion"]
                up = person_cfg["umbrales_produccion"]
                person = OnnxDetector(
                    model_path=BASE_DIR / "models" / "yolo_person.onnx",
                    imgsz=person_cfg["imgsz"],
                    conf_thres={"person": up["conf_persona"]},
                    iou_thres=up["iou_nms"],
                )
                epp = OnnxDetector(
                    model_path=BASE_DIR / "models" / "yolo_epp.onnx",
                    imgsz=yolo_cfg["imgsz"],
                    conf_thres=uy["conf_por_clase"],
                    iou_thres=uy["iou_nms"],
                    class_names=yolo_cfg["clases"],
                )
                _STATE = (person, epp)
    return _STATE


def analyze_image(im_bgr: np.ndarray) -> AssociationResult:
    """Dos etapas + asociacion geometrica sobre un marco BGR original."""
    person_det, epp_det = _load()
    people = person_det.predict(im_bgr)
    epps = [d for d in epp_det.predict(im_bgr) if d["class"] != PEOPLE_INDEX]
    people_d = [Detection(tuple(d["bbox"]), "person", d["conf"]) for d in people]
    epp_d = [Detection(tuple(d["bbox"]), d["class_name"], d["conf"]) for d in epps]
    return associate(epp_d, people_d)