"""Paridad F3-3.1: pipeline de /predict/frame vs resultados_u4/association_v1.

Contrato heredado de 2.4c: el postproceso ONNX puro debe reproducir los
veredictos por persona con umbrales D12. Criterios C1-C4 preregistrados en el
docstring de este modulo; C5 es informativo.
Uso: con venv activado y cwd en la raiz del repo:  python test_f3_parity.py
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
import time
from pathlib import Path

from api.inference.onnx_runner import decode_bytes_to_bgr

from api.config import BASE_DIR
from api.inference.pipeline import analyze_image
from api.logic.association import iou

CSV_REF = BASE_DIR / "resultados_u4" / "association_v1" / "veredictos_personas_d12.csv"
UMBRAL_IOU_EMPAREJADO = 0.99
UMBRAL_VEREDICTO = 0.95


def cargar_referencia() -> dict[str, list[dict]]:
    ref: dict[str, list[dict]] = {}
    with open(CSV_REF, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ref.setdefault(row["imagen"], []).append(row)
    return ref


def ruta_imagen(imagen: str) -> Path:
    for split in ("valid", "test"):
        p = BASE_DIR / "data" / split / "images" / imagen
        if p.exists():
            return p
    raise FileNotFoundError(imagen)


def main() -> int:
    ref = cargar_referencia()
    todas = sorted(
        {p.name for s in ("valid", "test")
         for p in (BASE_DIR / "data" / s / "images").glob("*.jpg")}
    )
    print(f"referencia: {len(ref)} imagenes con personas; universo {len(todas)}")

    n_personas = 0
    unassigned = 0
    ok_caja = 0
    ok_veredicto = 0
    fallos_c1: list[str] = []
    discrepancias: list[str] = []
    latencias: list[float] = []

    for imagen in todas:
        im = decode_bytes_to_bgr(ruta_imagen(imagen).read_bytes())
        t0 = time.perf_counter()
        res = analyze_image(im)
        latencias.append(time.perf_counter() - t0)
        n_personas += len(res.verdicts)
        unassigned += len(res.unassigned_epp)

        rows = ref.get(imagen, [])
        if len(rows) != len(res.verdicts):
            fallos_c1.append(f"{imagen}: csv {len(rows)} vs pipeline {len(res.verdicts)}")
            continue

        usados: set[int] = set()
        for row in rows:
            ref_box = tuple(json.loads(row["box"]))
            mejor_iou, mejor_v, mejor_idx = 0.0, None, -1
            for k, v in enumerate(res.verdicts):
                if k in usados:
                    continue
                s = iou(tuple(v.box), ref_box)
                if s > mejor_iou:
                    mejor_iou, mejor_v, mejor_idx = s, v, k
            if mejor_v is None or mejor_iou < UMBRAL_IOU_EMPAREJADO:
                discrepancias.append(f"{imagen} p{row['persona']}: sin emparejar (iou {mejor_iou:.3f})")
                continue
            usados.add(mejor_idx)
            ok_caja += 1
            ref_presente = set(row["presente"].split("|")) if row["presente"] else set()
            ref_faltante = set(row["faltante"].split("|")) if row["faltante"] else set()
            ref_cumple = row["cumple"] == "True"
            ref_epp = int(row["epp_asignadas"])
            if (set(mejor_v.present) == ref_presente
                    and set(mejor_v.missing) == ref_faltante
                    and mejor_v.compliant == ref_cumple
                    and len(mejor_v.epp_indices) == ref_epp):
                ok_veredicto += 1
            else:
                discrepancias.append(
                    f"{imagen} p{row['persona']}: pipeline {sorted(mejor_v.present)}/"
                    f"{sorted(mejor_v.missing)}/cumple={mejor_v.compliant}/epp={len(mejor_v.epp_indices)}"
                    f" vs csv {sorted(ref_presente)}/{sorted(ref_faltante)}/"
                    f"cumple={ref_cumple}/epp={ref_epp}")

    total_ref = sum(len(v) for v in ref.values())
    c1 = (n_personas == total_ref == 121) and not fallos_c1 and len(ref) == 71
    c2 = ok_caja == total_ref
    c3 = ok_veredicto >= UMBRAL_VEREDICTO * total_ref
    c4 = unassigned == 19

    print(f"C1 personas 121 y conteo por imagen: {'PASS' if c1 else 'FAIL'} {fallos_c1[:5]}")
    print(f"C2 emparejamiento IoU>=0.99: {'PASS' if c2 else 'FAIL'} ({ok_caja}/{total_ref})")
    print(f"C3 veredicto exacto >=95%: {'PASS' if c3 else 'FAIL'} ({ok_veredicto}/{total_ref})")
    print(f"C4 epp no asignadas == 19: {'PASS' if c4 else 'FAIL'} (obtenido {unassigned})")
    print(f"C5 latencia mediana por imagen: {statistics.median(latencias) * 1000:.1f} ms")
    for d in discrepancias:
        print("  DISCREPANCIA:", d)

    return 0 if (c1 and c2 and c3 and c4) else 1


if __name__ == "__main__":
    sys.exit(main())