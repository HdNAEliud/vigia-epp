"""Diagnostico forense de diferencias de conteo en etapa persona (F3-3.1).

Para cada imagen con conteo distinto al CSV de referencia imprime:
- cajas de referencia de veredictos_personas_d12.csv
- cajas de persona del pipeline (veredictos de asociacion)
- detecciones crudas de la etapa persona con su confianza, para distinguir
  volteos marginales (conf cercana a 0.25) de diferencias estructurales.
Uso: con venv activado y cwd en la raiz del repo:  python diagnostico_personas.py
"""
import csv

from PIL import Image

from api.config import BASE_DIR
from api.inference.pipeline import _load, analyze_image  # _load: solo diagnostico

CSV_REF = BASE_DIR / "resultados_u4" / "association_v1" / "veredictos_personas_d12.csv"

IMAGENES_PROBLEMA = [
    "PPE-165-_jpg.rf.4821dc7c291221e29412638abc49ef7f.jpg",
    "PPE-336-_jpg.rf.3ee6faebebed9c9b46a0e8b628259271.jpg",
    "PPE-520-_jpg.rf.28c9f25857a4f17d6b55461b81285610.jpg",
    "PPE-55-_jpg.rf.1add3ac201deacced5eb5a7ba6df605f.jpg",
    "PPE-698-_jpg.rf.0ab33911b15121e8fff59f5efef0fc36.jpg",
]

ref: dict[str, list[dict]] = {}
with open(CSV_REF, newline="", encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        ref.setdefault(row["imagen"], []).append(row)

person_det, _ = _load()

for nombre in IMAGENES_PROBLEMA:
    ruta = None
    for split in ("valid", "test"):
        p = BASE_DIR / "data" / split / "images" / nombre
        if p.exists():
            ruta = p
            break
    if ruta is None:
        print(f"{nombre}: NO ENCONTRADA")
        continue

    img = Image.open(ruta)
    res = analyze_image(img)
    crudas = person_det.predict(img)

    print(f"\n=== {nombre} (split={ruta.parent.parent.name}) ===")
    filas = ref.get(nombre, [])
    print(f"  CSV referencia: {len(filas)} personas")
    for row in filas:
        print(f"    ref p{row['persona']}: box={row['box']}")
    print(f"  Pipeline (veredictos): {len(res.verdicts)} personas")
    for v in res.verdicts:
        print(f"    p{v.person_index}: box={[round(c, 1) for c in v.box]} "
              f"present={v.present} epp={len(v.epp_indices)}")
    print(f"  Etapa persona cruda: {len(crudas)} detecciones")
    for d in sorted(crudas, key=lambda d: -d["conf"]):
        print(f"    conf={d['conf']:.3f} box={[round(c, 1) for c in d['bbox']]}")