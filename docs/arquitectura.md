# Arquitectura de despliegue — VigIA EPP (Unidad 4)

Version de frontend f4b-1 · build de API f3-ses-1 · commit de referencia 38dfdd6
Servicio: https://vigia-epp.onrender.com

## 1. Vista general

Un solo contenedor Docker sirve la API REST y el frontend estatico en el mismo
origen (D4). No hay CORS ni segundo servicio: el navegador carga index.html,
styles.css y app.js desde el mismo host que expone /predict/*.

    Navegador (PC / tablet / telefono)
        |  HTTPS, mismo origen
        v
    Render Web Service free — contenedor Docker
        FastAPI 0.115.6 + Uvicorn 0.34.0
        |-- StaticFiles("/") -> web/  (montado al final, las rutas API tienen prioridad)
        |-- /health
        |-- /predict/frame  -> pipeline de dos etapas + asociacion + tracker
        |-- /predict/scene  -> CNN de escena (U3)
        |-- /incidencias, /incidencias/{id}/evidencia -> SQLite
        v
    onnxruntime 1.20.1 (CPU) + OpenCV headless 5.1.0.95
    models/yolo_epp.onnx, models/yolo_person.onnx, models/cnn_scene.onnx

El contenedor NO incluye TensorFlow ni torch (D5): los tres modelos viajan en ONNX.

## 2. Pipeline de inferencia

1. Decodificacion: base64 (con o sin prefijo data:) -> bytes -> cv2.imdecode.
   Nunca cv2.imread con rutas (H18: rutas con acentos bajo OneDrive).
2. Etapa EPP: YOLOv8n fine-tuneado, imgsz 640, letterbox cv2 INTER_LINEAR + pad 114
   (D13), NMS por clase. Umbrales congelados D12: Gloves 0.20, Goggles 0.20,
   Hardhat 0.35, Safety Vest 0.25; iou_nms 0.45.
3. Etapa persona: YOLOv8n COCO original, imgsz 320, clase 0, conf 0.25 (D11).
   Existe porque la clase People del fine-tune no es operativa (H13).
4. Asociacion geometrica EPP->persona en el marco original (api/logic/association.py).
5. Veredicto por persona: present, missing, compliant. Responde RF2: que falta,
   no solo cumple/no cumple.
6. Memoria temporal (D3, solo si llega session_id): tracker IoU 0.3 + deque maxlen 5
   + histeresis k=3 de n=5, alerta por flanco de subida, max_age 5.
   Medicion: 14 alertas crudas -> 1 con histeresis (92.9%).
7. Persistencia de la alerta con evidencia JPEG en SQLite.

Carga perezosa con candado: los modelos se cargan en la primera inferencia, no al
arrancar. Por eso la primera llamada es mas lenta que el regimen.

## 3. Endpoints

### GET /health
Respuesta 200:
    {"estado":"ok","servicio":"vigia-epp-api","version":"0.1.0",
     "build":"f3-ses-1","rss_mb":79.8,"active_sessions":0,"incidents_total":0}
Uso: health check de plataforma cada 5 s, despertar el servicio (D7) y pastilla
de estado del frontend.

### POST /predict/frame
Solicitud (FrameRequest):
    {"image":"<base64 o data URL, requerido>",
     "frame_id": 0,            // opcional
     "session_id": "vigia-cam-..."}  // opcional; activa tracker e incidencias
Respuesta 200:
    {"frame_id":0,"session_id":"...",
     "persons":[{"person_index":0,"bbox":[x1,y1,x2,y2],
                 "present":["Gloves","Hardhat","Safety Vest"],
                 "missing":[],"compliant":true,"epp_indices":[...]}],
     "alerts":[{"incident_id":1,"track_id":0,"frame":2,
                "missing":["Hardhat"],"bbox":[...]}],
     "unassigned_epp":1,
     "metadata":{"width":640,"height":640,"n_persons":1}}
Sin session_id es stateless: no crea sesion, no emite alertas, no escribe incidencia.
Verificado con bateria de deltas y control positivo (V6.1/V6.2).
Errores: 400 imagen base64 invalida; 422 validacion de esquema.

### POST /predict/scene
Solicitud: {"image":"<base64>"}
Respuesta: {"probabilities":{...5 clases...},
            "metadata":{"width":...,"height":...,"model":"cnn_scene.onnx (MobileNetV2 U3, D2)"}}
Uso: respaldo cuando no hay personas detectadas (D2). No sustituye el veredicto
por persona.

### GET /incidencias?session_id=&limit=100
Respuesta: {"items":[...],"total":N}

### GET /incidencias/{incident_id}/evidencia
Respuesta 200 image/jpeg, Content-Disposition inline. 404 si no existe.

## 4. Frontend

Trio web con contrato de version comun f4b-1 (D16): index.html declara
meta vigia-build, app.js declara VERSION, styles.css lleva la cabecera. Enlaces
con ?v=f4b-1 para invalidar cache. Vigia de arranque que hace visible el fallo
si app.js no cargo, y criterio "Integridad de archivos" en el autodiagnostico.
Sin Tailwind CDN (D17): el diseno es autosuficiente y opera sin red.

Imagen canonica: lado mayor <= 1280 px, JPEG q=0.9. El MISMO blob alimenta el POST
y el overlay, de modo que las cajas coinciden 1:1 con el tensor que vio el modelo.
Video: getUserMedia + canvas, muestreo configurable 0.5-3.0 s (default 1.2 s),
session_id unico por corrida (H23). Alternativas de fuente: archivo de video y
foto fija, para demo sin camara.
Etiquetas en espanol solo en presentacion (D15); el contrato conserva la ontologia
canonica del dataset.

## 5. Recursos y rendimiento medidos

Cuota Render free: 0.1 CPU, 512 MB RAM. Build desde GitHub main con auto-deploy;
build medido 36 s. PORT inyectado 10000, leido por api/config.py.
RSS de contenedor: idle 73.8 MB, cargado 204.3 MB, delta 130.5 MB, headroom
307.7 MB (F3-3.4). Reproducciones independientes del delta: 129.4 y 130.2 MB.
Regimen /predict/frame: mediana 1194 ms (rango 1098-1200) tras el pin de hilos a 1
(H22). Primera llamada con carga de modelos: 1997 ms. Cumple RNF1 (video <= 2-3 s,
foto <= 5 s).
Artefactos: yolo_epp.onnx 12,750,257 B; yolo_person.onnx 12,698,162 B;
cnn_scene.onnx 8,944,633 B.

## 6. Limitaciones conocidas del despliegue

D6 — SQLite vive en /tmp del contenedor: el historico es EFIMERO entre reinicios
y swaps de deploy. Confirmado empiricamente. No se afirma persistencia real.
D7 — El servicio free duerme tras ~15 min sin trafico. Regla operativa: despertar
con una peticion antes de capturas, pruebas o demo. No medir durante el swap.
H22 — Bajo cuota CFS de 0.1 CPU, un hilo por sesion rinde mas que pools
sobre-suscritos (6698 ms -> 1194 ms).
H17 — Omision de anotacion de chaleco en un subconjunto del dataset, heredada por
el detector y por la CNN de escena. Es propiedad del etiquetado, no del modelo.
RNF4 — El panel no implementa autenticacion en U4. Se declara como desviacion
conocida; el sistema no realiza identificacion biometrica.

## 7. Plan B de demostracion

Nivel 1: video grabado del sistema funcionando (material de apoyo).
Nivel 2: fuentes alternativas en la app (archivo de video o foto fija) si la
camara del aula falla.
Nivel 3: servido local con uvicorn en el mismo origen, usando los modelos locales
(fuera de Git), si el internet del aula falla.