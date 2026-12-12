# VigIA EPP - contenedor de produccion (F3: API + frontend + modelos ONNX)
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api/ api/
COPY web/ web/
COPY models/ models/

# Render inyecta PORT; el default 7860 solo aplica en local.
CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT}"]