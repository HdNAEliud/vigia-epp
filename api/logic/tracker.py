"""Tracker por IoU + buffer circular + histeresis k-de-n (D3, F3-3.3).

Funciones puras con solo stdlib, auditables como association.py. Cada pista
guarda un deque(maxlen=n) de violaciones; una incidencia se confirma cuando
>= k de los ultimos n cuadros son violacion y se emite UNA alerta por flanco
de subida, no por cuadro. Sustituye a LSTM/GRU por los argumentos de D3:
sin secuencias etiquetadas, el parpadeo se resuelve a nivel de aplicacion y
"3 de 5 cuadros" es explicable ante NOM-017-STPS-2001.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from api.logic.association import PersonVerdict, iou

IOU_MATCH = 0.3
MAX_AGE = 5
N_WINDOW = 5
K_CONFIRM = 3


@dataclass
class Track:
    track_id: int
    box: tuple
    history: deque = field(default_factory=deque)
    confirmed: bool = False
    misses: int = 0
    last_frame: int = -1


@dataclass
class Alert:
    track_id: int
    frame: int
    box: tuple
    missing: list


class Tracker:
    """Asocia veredictos por persona entre cuadros y confirma infracciones."""

    def __init__(self, iou_match: float = IOU_MATCH, max_age: int = MAX_AGE,
                 n: int = N_WINDOW, k: int = K_CONFIRM):
        self.iou_match = iou_match
        self.max_age = max_age
        self.n = n
        self.k = k
        self.tracks: list[Track] = []
        self._next_id = 0

    def update(self, verdicts: list[PersonVerdict], frame: int) -> list[Alert]:
        """Empareja por IoU voraz, actualiza buffers y emite alertas por flanco."""
        pairs = []
        for ti, t in enumerate(self.tracks):
            for vi, v in enumerate(verdicts):
                s = iou(t.box, tuple(v.box))
                if s >= self.iou_match:
                    pairs.append((-s, ti, vi))
        pairs.sort()
        used_t: set[int] = set()
        used_v: set[int] = set()
        assign: dict[int, int] = {}
        for _s, ti, vi in pairs:
            if ti in used_t or vi in used_v:
                continue
            used_t.add(ti)
            used_v.add(vi)
            assign[vi] = ti

        alerts: list[Alert] = []
        for vi, v in enumerate(verdicts):
            if vi in assign:
                t = self.tracks[assign[vi]]
                t.box = tuple(v.box)
                t.misses = 0
                t.last_frame = frame
            else:
                t = Track(self._next_id, tuple(v.box), deque(maxlen=self.n))
                self._next_id += 1
                self.tracks.append(t)
            t.history.append(not v.compliant)
            conf = sum(t.history) >= self.k
            if conf and not t.confirmed:
                alerts.append(Alert(t.track_id, frame, tuple(v.box), list(v.missing)))
            t.confirmed = conf

        for t in list(self.tracks):
            if t.last_frame != frame:
                t.misses += 1
                if t.misses > self.max_age:
                    self.tracks.remove(t)
        return alerts