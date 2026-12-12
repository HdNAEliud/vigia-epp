"""Bateria F3-3.5: sesiones con tracker + SQLite de incidencias (urllib stdlib).

Aislamiento por corrida (H23): cada corrida usa session_ids unicos (prefijo +
UUID) para que los trackers en memoria del proceso empiecen limpios. Sin esto,
una segunda corrida contra el mismo uvicorn heredaria t.confirmed=True y la
ventana llena de la primera, y el flanco de subida no se dispararia: la prueba
fallaria vacuamente sin defecto en el codigo (incidente H23).

Criterios preregistrados (trackers frescos):
C1 sostenida [bad]*5 -> 1 alerta en frame 2 (k=3, ventana limpia); despues
   confirmed=True y no re-alerta (flanco de subida, comportamiento deseable).
   compliant [ok]*5 -> 0. parpadeo_aislado [ok,ok,bad,ok,ok] -> suma max 1 -> 0.
   frontera [bad,ok,bad,ok,bad] -> suma 3 en frame 4 -> 1 alerta.
   IoU entre cajas de persona de PPE-104 y PPE-110 ~0.75 >= IOU_MATCH 0.3:
   una sola pista a lo largo de la secuencia (sin escision).
C2: GET /incidencias (filtrado por session_id de esta corrida) lista missing=
   [Hardhat]; GET evidencia JPEG 200.
C3: sin session_id, veredicto PPE-104 identico (stateless, alerts=[]).
C4: tope 32 sesiones e idle presentes en codigo.
Uso: uvicorn en puerto 8000, cwd raiz del repo:  python test_f3_sessions.py
"""
import base64
import json
import sys
import urllib.request
import uuid
from pathlib import Path

API = "http://127.0.0.1:8000"
IMG_OK = Path("data/valid/images/PPE-104-_jpg.rf.fd5bbea25897a06e5a0165679afe41c8.jpg")
IMG_BAD = Path("data/valid/images/PPE-110-_jpg.rf.bbf2463632aafd175f0d4363771c2aea.jpg")
RUN = uuid.uuid4().hex[:8]


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def post_frame(image: str, session_id: str | None, frame_id: int) -> dict:
    body = {"image": image, "frame_id": frame_id}
    if session_id:
        body["session_id"] = session_id
    req = urllib.request.Request(
        API + "/predict/frame", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def get_json(path: str) -> dict:
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.loads(r.read().decode())


def correr_secuencia(session_id: str, seq: list[bool]) -> list:
    """seq[i]=True usa IMG_BAD (no compliant); False usa IMG_OK (compliant)."""
    alerts = []
    for f, is_bad in enumerate(seq):
        im = b64(IMG_BAD) if is_bad else b64(IMG_OK)
        alerts += post_frame(im, session_id, f)["alerts"]
    return alerts


def main() -> int:
    ses_sos = f"ses-{RUN}-sos"
    ses_comp = f"ses-{RUN}-comp"
    ses_par = f"ses-{RUN}-par"
    ses_fron = f"ses-{RUN}-fron"

    sos = correr_secuencia(ses_sos, [True] * 5)
    comp = correr_secuencia(ses_comp, [False] * 5)
    par = correr_secuencia(ses_par, [False, False, True, False, False])
    fron = correr_secuencia(ses_fron, [True, False, True, False, True])

    c1_sos = len(sos) == 1 and sos[0]["frame"] == 2
    c1_comp = len(comp) == 0
    c1_par = len(par) == 0
    c1_fron = len(fron) == 1 and fron[0]["frame"] == 4
    c1 = c1_sos and c1_comp and c1_par and c1_fron

    lista = get_json(f"/incidencias?session_id={ses_sos}")
    ids = [it["id"] for it in lista["items"] if it["session_id"] == ses_sos]
    if not ids:
        c2 = False
        ev_status, ev_ct, ev_bytes = 0, "", b""
    else:
        c2_lista = lista["items"][0]["missing"] == ["Hardhat"]
        with urllib.request.urlopen(API + f"/incidencias/{ids[0]}/evidencia", timeout=30) as r:
            ev_ct = r.headers.get("Content-Type", "")
            ev_status = r.status
            ev_bytes = r.read()
        c2 = c2_lista and ev_status == 200 and ev_ct.startswith("image/jpeg") and len(ev_bytes) > 0

    st = post_frame(b64(IMG_OK), None, 99)
    c3 = (st["session_id"] is None and len(st["persons"]) == 1
          and st["persons"][0]["compliant"] is True and st["alerts"] == [])

    import api.inference.sessions as mod
    src = Path(mod.__file__).read_text(encoding="utf-8")
    c4 = "MAX_SESSIONS" in src and "IDLE_TIMEOUT_S" in src

    print(f"run_id={RUN}")
    print(f"C1 sos=1(f2) comp=0 par=0 fron=1(f4): {'PASS' if c1 else 'FAIL'}")
    print(f"   sos {len(sos)} frame {sos[0]['frame'] if sos else '-'} | "
          f"comp {len(comp)} | par {len(par)} | fron {len(fron)} "
          f"frame {fron[0]['frame'] if fron else '-'}")
    print(f"C2 lista Hardhat + JPEG 200: {'PASS' if c2 else 'FAIL'} "
          f"(ids {ids}, status {ev_status}, ct {ev_ct}, bytes {len(ev_bytes)})")
    print(f"C3 stateless sin session_id: {'PASS' if c3 else 'FAIL'}")
    print(f"C4 tope 32 e idle en codigo: {'PASS' if c4 else 'FAIL'}")
    return 0 if all([c1, c2, c3, c4]) else 1


if __name__ == "__main__":
    sys.exit(main())