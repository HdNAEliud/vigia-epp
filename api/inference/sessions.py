"""Gestor de sesiones con tracker por session_id (F3-3.5).

Mantiene un diccionario de Tracker activos con eviction por tiempo idle y tope
de sesiones concurrentes para acotar RAM. El pipeline de dos etapas y la
asociacion geometrica viven en pipeline.py; aqui solo se guarda el estado
temporal por sesion y se emiten las alertas por flanco de subida.
"""
from __future__ import annotations

import threading
import time
from collections import OrderedDict
from io import BytesIO

from PIL import Image

from api.logic.association import AssociationResult
from api.logic.tracker import Tracker

MAX_SESSIONS = 32
IDLE_TIMEOUT_S = 600  # 10 minutos

_lock = threading.Lock()
_sessions: "OrderedDict[str, tuple[Tracker, float]]" = OrderedDict()


def get_or_create(session_id: str) -> Tracker:
    now = time.time()
    with _lock:
        # Eviction de sesiones idle
        expired = [k for k, (_, ts) in _sessions.items() if now - ts > IDLE_TIMEOUT_S]
        for k in expired:
            _sessions.pop(k, None)
        if session_id in _sessions:
            tracker, _ = _sessions[session_id]
            _sessions.move_to_end(session_id)
            _sessions[session_id] = (tracker, now)
            return tracker
        # Tope de sesiones: expulsa la mas antigua
        if len(_sessions) >= MAX_SESSIONS:
            _sessions.popitem(last=False)
        tracker = Tracker()
        _sessions[session_id] = (tracker, now)
        return tracker


def active_sessions() -> int:
    with _lock:
        return len(_sessions)


def encode_jpeg(image_bgr) -> bytes:
    """Codifica BGR uint8 a JPEG en memoria para evidencia de incidente."""
    import cv2
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    buf = BytesIO()
    Image.fromarray(rgb).save(buf, format="JPEG", quality=75)
    return buf.getvalue()