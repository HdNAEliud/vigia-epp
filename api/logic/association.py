"""Asociacion geometrica EPP->persona y veredicto RF2 por persona (bloque 2.4b).

Funciones puras con solo stdlib: no importa numpy ni onnxruntime, de modo que las
auto-pruebas corren en cualquier entorno y la logica es auditable (D3).
Cajas xyxy en pixeles, en un mismo marco de referencia. Protocolo de marcos: la
etapa persona (imgsz 320) y la etapa EPP (imgsz 640) producen cajas en letterbox
distintos; el endpoint de F3 reescala ambas al marco original antes de asociar.
Aqui no se reescala nada.
Costo asimetrico (Doc. Maestro 3.3): asignar un EPP a la persona equivocada produce
un falso negativo del sistema (grave); no asignar un EPP real produce una alerta
extra (tolerada). Por eso la asignacion es uno-a-uno por caja EPP y la contencion
exige mayoria del area dentro.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

Box = tuple[float, float, float, float]

RF2_REQUIRED: tuple[str, ...] = ("Hardhat", "Safety Vest", "Gloves")
MIN_CONTAINMENT = 0.5            # criterio primario: mayoria del area EPP dentro
FALLBACK_MIN_CONTAINMENT = 0.25  # respaldo: centro dentro y al menos un cuarto


@dataclass(frozen=True)
class Detection:
    box: Box
    label: str
    conf: float = 1.0


@dataclass
class PersonVerdict:
    person_index: int
    box: Box
    present: list[str]
    missing: list[str]
    compliant: bool
    epp_indices: list[int] = field(default_factory=list)


@dataclass
class AssociationResult:
    verdicts: list[PersonVerdict]
    unassigned_epp: list[int]


def _area(b: Box) -> float:
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _inter(a: Box, b: Box) -> float:
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return w * h


def iou(a: Box, b: Box) -> float:
    inter = _inter(a, b)
    union = _area(a) + _area(b) - inter
    return inter / union if union > 0.0 else 0.0


def containment(inner: Box, outer: Box) -> float:
    a = _area(inner)
    return _inter(inner, outer) / a if a > 0.0 else 0.0


def center_inside(inner: Box, outer: Box) -> bool:
    cx = (inner[0] + inner[2]) / 2.0
    cy = (inner[1] + inner[3]) / 2.0
    return outer[0] <= cx <= outer[2] and outer[1] <= cy <= outer[3]


def _score(epp: Box, person: Box) -> float | None:
    c = containment(epp, person)
    if c >= MIN_CONTAINMENT:
        return c
    if c >= FALLBACK_MIN_CONTAINMENT and center_inside(epp, person):
        return c
    return None


def associate(epp: Sequence[Detection],
              people: Sequence[Detection]) -> AssociationResult:
    """Asigna cada caja EPP a lo sumo a una persona (greedy por contencion)."""
    pairs = []
    for i, e in enumerate(epp):
        for j, p in enumerate(people):
            s = _score(e.box, p.box)
            if s is not None:
                pairs.append((-s, i, j))
    pairs.sort()  # determinista: score descendente, luego indices crecientes
    used_epp: set[int] = set()
    assigned: dict[int, list[int]] = {j: [] for j in range(len(people))}
    for _neg_s, i, j in pairs:
        if i in used_epp:
            continue
        used_epp.add(i)
        assigned[j].append(i)
    verdicts = []
    for j, p in enumerate(people):
        idxs = sorted(assigned[j])
        present = sorted({epp[i].label for i in idxs})
        missing = [r for r in RF2_REQUIRED if r not in present]
        verdicts.append(PersonVerdict(j, p.box, present, missing, not missing, idxs))
    unassigned = [i for i in range(len(epp)) if i not in used_epp]
    return AssociationResult(verdicts, unassigned)


def _self_test() -> list[str]:
    """Auto-pruebas con casos construidos. Ejecutar: python -m api.logic.association"""
    from math import isclose
    hechos: list[str] = []

    def caso(nombre: str, cond: bool) -> None:
        assert cond, nombre
        hechos.append(nombre)
        print("PASS", nombre)

    p0 = Detection((0.0, 0.0, 100.0, 200.0), "person")
    p1 = Detection((100.0, 0.0, 200.0, 200.0), "person")

    caso("t01_iou_identica_disjunta_tercio",
         isclose(iou((0, 0, 10, 10), (0, 0, 10, 10)), 1.0)
         and iou((0, 0, 10, 10), (20, 20, 30, 30)) == 0.0
         and isclose(iou((0, 0, 10, 10), (5, 0, 15, 10)), 1 / 3))
    caso("t02_contencion_uno_medio_cero",
         containment((2, 2, 4, 4), (0, 0, 10, 10)) == 1.0
         and containment((0, 0, 10, 10), (5, 0, 15, 10)) == 0.5
         and containment((3, 3, 3, 3), (0, 0, 10, 10)) == 0.0)
    caso("t03_centro_dentro_incluye_borde",
         center_inside((80, 40, 120, 60), (0, 0, 100, 100))
         and not center_inside((90, 40, 130, 60), (0, 0, 100, 100)))
    r = associate([Detection((-60, 40, 160, 60), "Hardhat")],
                  [Detection((0, 0, 100, 100), "person")])
    caso("t04_respaldo_centro_contencion_045", r.verdicts[0].epp_indices == [0])
    r = associate([Detection((-200, 40, 240, 60), "Hardhat")],
                  [Detection((0, 0, 100, 100), "person")])
    caso("t05_respaldo_rechaza_contencion_023", r.unassigned_epp == [0])
    r = associate([Detection((80, 10, 120, 40), "Hardhat")], [p0, p1])
    caso("t06_uno_a_uno_caja_ambigua",
         r.verdicts[0].epp_indices == [0] and r.verdicts[1].epp_indices == []
         and r.unassigned_epp == [])
    r = associate([], [p0])
    caso("t07_persona_sin_epp_incumplimiento_total",
         r.verdicts[0].missing == list(RF2_REQUIRED)
         and not r.verdicts[0].compliant)
    r = associate([Detection((10, 10, 50, 40), "Hardhat"),
                   Detection((10, 60, 60, 140), "Safety Vest"),
                   Detection((10, 150, 30, 170), "Gloves")], [p0])
    caso("t08_cumplimiento_completo",
         r.verdicts[0].compliant and r.verdicts[0].missing == [])
    r = associate([Detection((10, 150, 30, 170), "Gloves"),
                   Detection((40, 150, 60, 170), "Gloves")], [p0, p1])
    caso("t09_dos_guantes_misma_persona",
         r.verdicts[0].present == ["Gloves"]
         and r.verdicts[1].missing == list(RF2_REQUIRED))
    r = associate([Detection((10, 10, 40, 30), "Goggles")], [p0])
    caso("t10_goggles_no_satisface_rf2",
         r.verdicts[0].present == ["Goggles"]
         and r.verdicts[0].missing == list(RF2_REQUIRED))
    r = associate([Detection((500, 500, 540, 540), "Hardhat")], [p0])
    caso("t11_epp_sin_persona_reportado", r.unassigned_epp == [0])
    r0 = associate([], [])
    caso("t12_vacios_y_degenerados",
         r0.verdicts == [] and r0.unassigned_epp == []
         and iou((0, 0, 0, 0), (0, 0, 10, 10)) == 0.0
         and containment((0, 0, 0, 0), (0, 0, 10, 10)) == 0.0)
    return hechos


if __name__ == "__main__":
    import sys
    hechos = _self_test()
    print(f"auto-pruebas: {len(hechos)}/{len(hechos)} PASS")
    sys.exit(0)