"""Bateria F3-3.3: tracker IoU + deque + histeresis k-de-n (D3).

Secuencia mixta preregistrada: 40 cuadros, una persona, caja constante
(100,100,300,500); violaciones en {3,7}, 10..19 y {25,31}.
C1 crudas=14 y histeresis=1; C2 una pista; C4 expira tras 6 vacios; C5 stdlib.
C3 (expectativa v1 mal derivada, corregida con derivacion): confirma en el
cuadro 11 porque la ventana en 11 es {7,8,9,10,11} con violaciones 7,10,11;
el parpadeo previo en 7 acelera un cuadro la confirmacion. k-de-n cuenta
violaciones en ventana, no consecutivas: propiedad del diseno, no defecto.
C6 (control preregistrado): secuencia limpia (violaciones solo 10..19)
confirma en el cuadro 12: latencia k=3 cuadros con ventana limpia.
Uso: venv activado, cwd en la raiz del repo:  python test_f3_tracker.py
"""
import sys

from api.logic.association import PersonVerdict
from api.logic.tracker import Tracker

BOX = (100.0, 100.0, 300.0, 500.0)
VIOL_MIX = {3, 7, 25, 31} | set(range(10, 20))
VIOL_CLEAN = set(range(10, 20))


def veredicto(frame: int, viol: set) -> PersonVerdict:
    if frame in viol:
        return PersonVerdict(0, BOX, ["Gloves", "Safety Vest"], ["Hardhat"], False, [])
    return PersonVerdict(0, BOX, ["Gloves", "Hardhat", "Safety Vest"], [], True, [])


def correr(viol: set, n_frames: int):
    tr = Tracker()
    raw = 0
    events = []
    for f in range(n_frames):
        v = veredicto(f, viol)
        raw += 0 if v.compliant else 1
        events += tr.update([v], f)
    return tr, raw, events


def main() -> int:
    tr, raw, events = correr(VIOL_MIX, 40)
    c1 = raw == 14 and len(events) == 1
    c2 = tr._next_id == 1
    c3 = len(events) == 1 and events[0].frame == 11
    for f in range(40, 46):
        tr.update([], f)
    c4 = len(tr.tracks) == 0
    import api.logic.tracker as mod
    with open(mod.__file__, encoding="utf-8") as fh:
        src = fh.read()
    c5 = "import numpy" not in src and "onnxruntime" not in src
    _tr2, _raw2, ev2 = correr(VIOL_CLEAN, 30)
    c6 = len(ev2) == 1 and ev2[0].frame == 12

    for f in (10, 11, 12):
        ventana = [g for g in range(f - 4, f + 1)]
        print(f"  traza cuadro {f}: ventana {ventana} violaciones "
              f"{[g for g in ventana if g in VIOL_MIX]}")
    print(f"C1 crudas=14 histeresis=1: {'PASS' if c1 else 'FAIL'} (crudas {raw}, hist {len(events)})")
    print(f"C2 una pista en 40 cuadros: {'PASS' if c2 else 'FAIL'} (creadas {tr._next_id})")
    print(f"C3 confirmacion cuadro 11 (mixta): {'PASS' if c3 else 'FAIL'} (frames {[e.frame for e in events]})")
    print(f"C4 expira tras 6 vacios: {'PASS' if c4 else 'FAIL'} (pistas {len(tr.tracks)})")
    print(f"C5 solo stdlib: {'PASS' if c5 else 'FAIL'}")
    print(f"C6 latencia k=3 con ventana limpia: {'PASS' if c6 else 'FAIL'} (frames {[e.frame for e in ev2]})")
    if c1:
        print(f"reduccion de alertas por parpadeo: {(raw - len(events)) / raw:.1%}")
    return 0 if all([c1, c2, c3, c4, c5, c6]) else 1


if __name__ == "__main__":
    sys.exit(main())