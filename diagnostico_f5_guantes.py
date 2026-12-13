"""Forense F5: por que el detector no produce cajas de Gloves en datos nuevos.
Barrido de confianza sobre las 12 imagenes canonicas de f5_reales.
Diagnostico unicamente: no modifica models/yolo_config.json ni los umbrales D12
y no consume la API remota."""
import json
from pathlib import Path

import cv2
import numpy as np

from api.inference.onnx_runner import OnnxDetector

RAIZ = Path(__file__).resolve().parent
CANON = RAIZ / "resultados_u4" / "f5_reales" / "canonical"
MODELO = RAIZ / "models" / "yolo_epp.onnx"
NOMBRES = ["Gloves", "Goggles", "Hardhat", "People", "Safety Vest"]
CONFES = [0.20, 0.10, 0.05, 0.01]


def cargar(ruta: Path) -> np.ndarray:
    im = cv2.imdecode(np.frombuffer(ruta.read_bytes(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"OpenCV no decodifica: {ruta}")
    return im


def main() -> None:
    archivos = sorted(CANON.glob("*.jpg"))
    if len(archivos) != 12:
        raise SystemExit(f"esperaba 12 canonicas, encontre {len(archivos)} en {CANON}")
    filas = []
    for conf in CONFES:
        det = OnnxDetector(MODELO, 640, conf, 0.45, NOMBRES)
        for ruta in archivos:
            dets = det.predict(cargar(ruta))
            g = [d for d in dets if d["class_name"] == "Gloves"]
            filas.append({
                "conf": conf,
                "archivo": ruta.name,
                "n_total": len(dets),
                "n_gloves": len(g),
                "conf_max_gloves": round(max(d["conf"] for d in g), 4) if g else None,
                "altos_gloves_px": [round(d["bbox"][3] - d["bbox"][1], 1) for d in g],
                "clases": sorted({d["class_name"] for d in dets}),
            })
        del det
    out = RAIZ / "resultados_u4" / "f5_reales" / "forense_guantes.json"
    out.write_text(json.dumps(filas, indent=2), encoding="utf-8")
    for conf in CONFES:
        sub = [f for f in filas if f["conf"] == conf]
        con = sum(1 for f in sub if f["n_gloves"] > 0)
        print(f"conf {conf:.2f}: imagenes con >=1 caja Gloves = {con}/{len(sub)}")
    print("detalle a conf 0.05:")
    for f in (f for f in filas if f["conf"] == 0.05):
        print(f"  {f['archivo']}: n_gloves={f['n_gloves']} conf_max={f['conf_max_gloves']} "
              f"altos={f['altos_gloves_px']} clases={f['clases']}")
    print(f"evidencia guardada en {out}")


if __name__ == "__main__":
    main()