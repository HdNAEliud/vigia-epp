"""Postproceso ONNX puro para YOLOv8 (produccion, D5).

Replica el pre/postproceso de ultralytics con numpy + onnxruntime + OpenCV
headless, sin ultralytics ni torch en el contenedor. El letterbox usa
cv2.resize INTER_LINEAR + cv2.copyMakeBorder para coincidir con la referencia
2.4c computada con ultralytics (D13, H19): PIL BILINEAR volteaba detecciones
marginales alrededor de los umbrales congelados D12.
Contrato de entrada: arreglo BGR uint8 HWC (decodificado con OpenCV).
Contrato de salida: detecciones xyxy en el marco original.
"""
from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import onnxruntime as ort

PAD_VALUE = 114  # gris de letterbox de ultralytics
cv2.setNumThreads(1)  # pool de OpenCV a un hilo bajo cuota CFS (H22)


def decode_bytes_to_bgr(data: bytes) -> np.ndarray:
    """Decodifica bytes de imagen (JPEG/PNG) a BGR uint8 con OpenCV.
    Nunca se usa cv2.imread con rutas: en Windows las rutas con caracteres no
    ASCII llegan truncadas al decoder ANSI (H18); aqui siempre hay bytes."""
    buf = np.frombuffer(data, dtype=np.uint8)
    im = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError("OpenCV no pudo decodificar los bytes de imagen")
    return im


def decode_base64_to_bgr(data: str) -> np.ndarray:
    """base64 (con o sin prefijo data:) -> BGR uint8."""
    if "," in data:
        data = data.split(",", 1)[1]
    return decode_bytes_to_bgr(base64.b64decode(data))


def letterbox(im_bgr: np.ndarray, size: int) -> tuple[np.ndarray, float, tuple[float, float]]:
    """Replica ultralytics LetterBox(auto=False, stride 32, pad 114):
    resize INTER_LINEAR y borde simetrico constante.
    Devuelve (imagen con letterbox, ratio, (dw, dh))."""
    h, w = im_bgr.shape[:2]
    r = min(size / h, size / w)
    nw, nh = int(round(w * r)), int(round(h * r))
    dw, dh = (size - nw) / 2.0, (size - nh) / 2.0
    if (w, h) != (nw, nh):
        im_bgr = cv2.resize(im_bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im_bgr = cv2.copyMakeBorder(im_bgr, top, bottom, left, right,
                                cv2.BORDER_CONSTANT, value=(PAD_VALUE,) * 3)
    return im_bgr, r, (dw, dh)


def preprocess(im_bgr: np.ndarray, imgsz: int) -> tuple[np.ndarray, float, tuple[float, float]]:
    """letterbox + BGR->RGB + /255 + NCHW float32 contiguo."""
    im, r, pad = letterbox(im_bgr, imgsz)
    x = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    x = np.ascontiguousarray(x.transpose(2, 0, 1)[None])
    return x, r, pad


def xywh_to_xyxy(xywh: np.ndarray) -> np.ndarray:
    """[x_center, y_center, w, h] -> [x1, y1, x2, y2]."""
    xyxy = np.empty_like(xywh)
    xyxy[:, 0] = xywh[:, 0] - xywh[:, 2] / 2
    xyxy[:, 1] = xywh[:, 1] - xywh[:, 3] / 2
    xyxy[:, 2] = xywh[:, 0] + xywh[:, 2] / 2
    xyxy[:, 3] = xywh[:, 1] + xywh[:, 3] / 2
    return xyxy


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float) -> np.ndarray:
    """Non-Maximum Suppression voraz; devuelve indices a conservar."""
    x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    areas = (x2 - x1) * (y2 - y1)
    order = scores.argsort()[::-1]
    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(i)
        if order.size == 1:
            break
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
        iou = inter / (areas[i] + areas[order[1:]] - inter)
        order = order[np.where(iou <= iou_threshold)[0] + 1]
    return np.array(keep, dtype=int)


def postprocess(
    output: np.ndarray,
    conf_thres: float | dict[str, float],
    iou_thres: float,
    nc: int,
    ratio: float,
    pad: tuple[float, float],
    original_shape: tuple[int, int],
    class_names: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Decodifica salida [1, 4+nc, anclas], filtra, NMS por clase (semantica
    ultralytics agnostic=False) y reescala al marco original (h, w)."""
    output = output[0].transpose(1, 0)  # [anclas, 4+nc]
    xywh = output[:, :4]
    scores = output[:, 4:4 + nc]
    class_ids = np.argmax(scores, axis=1)
    confs = np.max(scores, axis=1)

    if isinstance(conf_thres, dict):
        if class_names is None:
            raise ValueError("umbrales por clase requieren class_names")
        thr = np.array([conf_thres.get(n, np.inf) for n in class_names], dtype=np.float32)
        mask = confs >= thr[class_ids]
    else:
        mask = confs >= conf_thres

    xywh, confs, class_ids = xywh[mask], confs[mask], class_ids[mask]
    if len(xywh) == 0:
        return []

    xyxy = xywh_to_xyxy(xywh)
    keep: list[int] = []
    for c in np.unique(class_ids):
        idx = np.where(class_ids == c)[0]
        keep.extend(idx[nms(xyxy[idx], confs[idx], iou_thres)].tolist())
    order = sorted(keep, key=lambda i: -confs[i])
    keep_arr = np.array(order, dtype=int) if order else np.array([], dtype=int)
    xyxy, confs, class_ids = xyxy[keep_arr], confs[keep_arr], class_ids[keep_arr]

    xyxy[:, [0, 2]] = (xyxy[:, [0, 2]] - pad[0]) / ratio
    xyxy[:, [1, 3]] = (xyxy[:, [1, 3]] - pad[1]) / ratio
    h, w = original_shape
    xyxy[:, [0, 2]] = np.clip(xyxy[:, [0, 2]], 0, w)
    xyxy[:, [1, 3]] = np.clip(xyxy[:, [1, 3]], 0, h)

    return [
        {
            "bbox": xyxy[i].tolist(),
            "conf": float(confs[i]),
            "class": int(class_ids[i]),
            "class_name": class_names[int(class_ids[i])] if class_names else None,
        }
        for i in range(len(xyxy))
    ]


class OnnxDetector:
    """Sesion ONNX de YOLO cargada una sola vez, reutilizada por inferencia."""

    def __init__(
        self,
        model_path: str | Path,
        imgsz: int,
        conf_thres: float | dict[str, float],
        iou_thres: float,
        class_names: list[str] | None = None,
    ):
        self.imgsz = imgsz
        self.conf_thres = conf_thres
        self.iou_thres = iou_thres
        self.class_names = class_names

        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        # Cuota CFS de 0.1 CPU en Render free: un hilo evita throttling por
        # sobre-suscripcion de pools (H22). No altera el grafo ni los umbrales.
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.session = ort.InferenceSession(
            str(model_path), sess_options=opts, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

        nc = self.session.get_outputs()[0].shape[1] - 4
        if class_names is None:
            if nc == 5:
                self.class_names = ["Gloves", "Goggles", "Hardhat", "People", "Safety Vest"]
            elif nc == 80:
                self.class_names = ["person"] + [f"class_{i}" for i in range(1, 80)]
            else:
                self.class_names = [f"class_{i}" for i in range(nc)]

    def predict(self, im_bgr: np.ndarray) -> list[dict[str, Any]]:
        """Inferencia + postproceso sobre un arreglo BGR uint8."""
        tensor, ratio, pad = preprocess(im_bgr, self.imgsz)
        output = self.session.run([self.output_name], {self.input_name: tensor})[0]
        return postprocess(
            output, self.conf_thres, self.iou_thres, len(self.class_names),
            ratio, pad, im_bgr.shape[:2], self.class_names)