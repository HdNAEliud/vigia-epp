"""Bateria A/B: letterbox PIL vs cv2 en la etapa persona (diagnostico F3-3.1).

Hipotesis preregistrada: la referencia 2.4c uso preprocesamiento cv2
(ultralytics); produccion usa PIL (D5). Criterio de confirmacion: con cv2,
las 5 imagenes diagnosticadas deben reproducir el conteo del CSV:
PPE-165 -> 1, PPE-336 -> 0, PPE-520 -> 3, PPE-55 -> 2, PPE-698 -> 4.
Uso: venv activado, cwd en la raiz del repo:  python diagnostico_resize.py
"""
import json

import cv2
import numpy as np
from PIL import Image

from api.config import BASE_DIR
from api.inference.onnx_runner import OnnxDetector, postprocess

IMAGENES = [
    ("PPE-165-_jpg.rf.4821dc7c291221e29412638abc49ef7f.jpg", 1),
    ("PPE-336-_jpg.rf.3ee6faebebed9c9b46a0e8b628259271.jpg", 0),
    ("PPE-520-_jpg.rf.28c9f25857a4f17d6b55461b81285610.jpg", 3),
    ("PPE-55-_jpg.rf.1add3ac201deacced5eb5a7ba6df605f.jpg", 2),
    ("PPE-698-_jpg.rf.0ab33911b15121e8fff59f5efef0fc36.jpg", 4),
]

cfg = json.loads((BASE_DIR / "models" / "person_config.json").read_text(encoding="utf-8"))
conf = cfg["umbrales_produccion"]["conf_persona"]
iou = cfg["umbrales_produccion"]["iou_nms"]
imgsz = cfg["imgsz"]
det = OnnxDetector(BASE_DIR / "models" / "yolo_person.onnx", imgsz, {"person": conf}, iou)


def letterbox_cv2(im_bgr: np.ndarray, size: int):
    """Replica ultralytics LetterBox(auto=False): resize INTER_LINEAR + borde 114."""
    h, w = im_bgr.shape[:2]
    r = min(size / h, size / w)
    nw, nh = int(round(w * r)), int(round(h * r))
    dw, dh = (size - nw) / 2.0, (size - nh) / 2.0
    if (w, h) != (nw, nh):
        im_bgr = cv2.resize(im_bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im_bgr = cv2.copyMakeBorder(im_bgr, top, bottom, left, right,
                                cv2.BORDER_CONSTANT, value=(114, 114, 114))
    return im_bgr, r, (dw, dh)


def leer_bgr(ruta):
    """Lee la imagen sin cv2.imread: en Windows las rutas con caracteres no
    ASCII (Practicas) llegan truncadas al decoder ANSI y imread devuelve None
    (se registrara como hallazgo H18). Se lee por bytes y se usa imdecode."""
    buf = np.frombuffer(ruta.read_bytes(), dtype=np.uint8)
    im = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"No se pudo decodificar la imagen: {ruta}")
    return im


def correr_cv2(ruta):
    im = leer_bgr(ruta)
    lb, r, pad = letterbox_cv2(im, imgsz)
    x = cv2.cvtColor(lb, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    x = np.ascontiguousarray(x.transpose(2, 0, 1)[None])
    out = det.session.run([det.output_name], {det.input_name: x})[0]
    return postprocess(out, {"person": conf}, iou, 80, r, pad, im.shape[:2], det.class_names)


for nombre, esperado in IMAGENES:
    ruta = next(p for s in ("valid", "test")
                if (p := BASE_DIR / "data" / s / "images" / nombre).exists())
    pil = det.predict(Image.open(ruta))
    cv = correr_cv2(ruta)
    print(f"{nombre[:12]} csv={esperado} pil={len(pil)} cv2={len(cv)}")
    print("   pil :", [f"{d['conf']:.3f}" for d in sorted(pil, key=lambda d: -d["conf"])])
    print("   cv2 :", [f"{d['conf']:.3f}" for d in sorted(cv, key=lambda d: -d["conf"])])