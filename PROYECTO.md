# PROYECTO.md — VigIA EPP (Unidad 4)

| Campo | Valor |
|---|---|
| Actualizado | 2026-12-13 (reorganización estructural; estados al día) |
| Estado | U4 EN CURSO |
| Fase actual | F4 y F5 CERRADAS; fix f4b-2 (H30) verificado en local |
| Bloque siguiente | Commit f4b-2 + confirmación live; después F6 |
| Entrega final U4 | Semana del 14 de diciembre de 2026 [PENDIENTE: fecha y hora exactas] |
| Repo | https://github.com/HdNAEliud/vigia-epp · rama main |
| HEAD confirmado en remoto | 59b3384 (cierre de verificación F4) |
| Commits de referencia | 10287e3 (2.3) · 1d8f4d1 (2.4) · 34e5d5d (F3-3.1) · 306e5dc (F3-3.2) · 91d62b6 (F3-3.3) · 350d9d0 (H20) · f3f54dc (H21) · 8cc026e (F3-3.4) · 0db2a56 (docs 3.4) · e8cc2ea (F3-3.5) · 672f040 (F3) · 487a518 (F4-4.1 v1) · d9bb527 y 38dfdd6 (trío f4b-1) · f64a513 (forense F5 + arquitectura) · 59b3384 (cierre verificación F4) |

> **SESIÓN NUEVA / OTRA IA:** lee este archivo COMPLETO antes de proponer o tocar nada.
> No recetes fases cerradas. No inventes cifras, métricas, rutas ni resultados: todo dato
> ausente se marca `[PENDIENTE]`. Documentos compañeros obligatorios (pídelos si no están
> adjuntos): `VigIA_EPP_Documento_Maestro.md`, `Guia_Proyecto_Asignatura_VCyML.pdf`,
> `Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx`, `U1A3.22ISC006.pdf`,
> `U2A3.22ISC006.pdf`, `U3A3.22ISC006.pdf`.

---

## 1. Objetivo y origen

- **Asignatura:** Visión por Computadora y Machine Learning (INM-2508).
- **Institución:** Instituto Tecnológico Superior de Ébano, S.L.P.
- **Programa:** Ingeniería en Sistemas Computacionales, 9.º semestre. Aula B-12.
- **Docente:** M.T.I. José Refugio Ruiz García.
- **Proyecto:** VigIA EPP — verificación de Equipo de Protección Personal en obras de
  construcción mediante visión por computadora. Analiza imágenes de cámaras ya instaladas
  y alerta cuando una persona no porta casco, chaleco reflejante o guantes.
- **Principio rector:** apoya al personal de seguridad, no lo reemplaza. Sin biometría.
- **Integrantes:** Eliud Aram Gámez Ramos (operador principal de sesiones: Takis),
  Rosa Karina Orduña Puga, Lehidy Itzarely Ibarra Reyes.
- **No. de control para nombres de archivo:** 22ISC006 [PENDIENTE: confirmar de quién].
- **Formato de entrega:** `UXA3.NoControl.pdf` (sin espacios). Valor: 40 % de la unidad,
  mínimo aprobatorio 28/40.

---

## 2. Entorno

### 2.1 Equipo local y rutas

- **SO:** Windows 11. **Editor:** VS Code con el workspace ABIERTO EN `vigia-epp`
  (NUNCA en la carpeta externa `U4 Final`: esa confusión ya costó un incidente en F0).
- **Raíz del repo** (ruta absoluta, con espacios y bajo OneDrive):
  `C:\Users\marad\OneDrive\Desktop\9no Semestre\Machine Leearning - Cuco\Prácticas\U4 Final\vigia-epp`
- **PowerShell 5.1:** NO soporta `&&`. Usar `;` o líneas separadas. Rutas con espacios
  SIEMPRE entre comillas.
- **venv:** `.venv` (Python 3.13.4). Activar: `.venv\Scripts\Activate.ps1` (prompt `(.venv)`).
- TensorFlow 2.21 CPU. En Windows nativo TF >= 2.11 NO usa GPU: el aviso
  "TensorFlow GPU support is not available on native Windows" es esperado, no un error.
- **GPU local:** NVIDIA GeForce RTX 4060 Laptop (8 GB VRAM) + Intel Core i7-13620H.
  torch 2.14.1+cu126, CUDA True. Entrenar conectado a la corriente.
- **Notebooks:** Jupyter dentro de VS Code. Colab queda solo como plan B (D10).
- **ffmpeg NO instalado** (ffprobe ausente): metadatos de video vía Shell.Application
  o reproducción en navegador.

### 2.2 Producción (contenedor)

- onnxruntime 1.20.1, fastapi 0.115.6, uvicorn 0.34.0, pillow 11.1.0, numpy 2.1.3,
  opencv-python-headless 5.1.0.95 (D13, pin corregido en H20).
- El contenedor NO lleva TensorFlow (D5 extendida).
- Entorno de entrenamiento fijado en `requirements-dev.txt` (torch, torchvision,
  ultralytics 8.4.231, ipykernel, tf2onnx, onnx, opencv, pyyaml).

### 2.3 Nube

- Render Web Service plan free, SIN método de pago (verificado en Billing).
  0.1 CPU / 512 MB RAM. Duerme tras ~15 min sin tráfico: despertar con una petición HTTP
  antes de capturas, pruebas o demo. Health check de plataforma: `GET /health` cada 5 s.
- Render inyecta `PORT` (observado: 10000); `api/config.py` lo respeta.
- Build de Render desde GitHub con auto-deploy encendido (cada push a main dispara build;
  no hay botón que oprimir, solo esperar live y verificar con el campo `build` de `/health`).

### 2.4 Datos

- Dataset: Roboflow Universe "PPE Detection" (CC BY 4.0), formato YOLOv8, 5 clases en orden:
  Gloves, Goggles, Hardhat, People, Safety Vest. Splits 1124/60/20 copiados en `data/`
  (ignorada por Git). Conteos verificados el 2026-12-09.
- Video y foto propios (F5): capturados por el equipo con cámara de teléfono; edición de
  encuadre en editor de video gratuito (sin costo).

---

## 3. Estado de fases

| Fase | Contenido | Estado |
|---|---|---|
| U1 | Planeación, requisitos, dataset, TDA, roles | CERRADA (entregada 2026-09-10) |
| U2 | Baseline MLP + comparación de nube | CERRADA (entregada 2026-10-15) |
| U3 | CNN MobileNetV2 + fine-tuning + comparación | CERRADA (entregada 2026-11-12) |
| F0 | PROYECTO.md, estructura, entorno, check_env | CERRADA 2026-12-09 |
| F1 | API mínima + Docker + deploy Render | CERRADA 2026-12-09 |
| F2-2.1 | Dataset en data/ con conteos verificados | CERRADA 2026-12-09 |
| F2-2.2 | CNN de U3 a ONNX podada y verificada | CERRADA 2026-12-10 |
| F2-2.3 | Notebook de entrenamiento YOLOv8n local | CERRADA 2026-12-10 (10287e3) |
| F2-2.4 | Lógica de asociación EPP-persona con pruebas | CERRADA 2026-12-12 (1d8f4d1) |
| F3-3.1 | /predict/frame, postproceso ONNX puro, paridad 121/121 vs 2.4c | CERRADA 2026-12-12 (34e5d5d) |
| F3-3.2 | /predict/scene con cnn_scene.onnx (D2), paridad TF-ONNX 9.83e-07 | CERRADA 2026-12-12 (306e5dc) |
| F3-3.3 | Tracker IoU + deque + histéresis k-de-n (D3), 14 a 1 alertas (92.9 %) | CERRADA 2026-12-12 (91d62b6) |
| F3-3.4 | Pin de hilos ORT/OpenCV a 1 bajo cuota CFS; RSS de contenedor | CERRADA 2026-12-12 (8cc026e) |
| F3-3.5 | Sesiones con tracker + SQLite de incidencias (D6, RF4) | CERRADA 2026-12-12 (e8cc2ea) |
| F3 | Integración API completa: frame, scene, tracker, histéresis, SQLite, redeploy | CERRADA 2026-12-12 (672f040, evidencia remota build f3-ses-1) |
| F4-4.1 | Vista foto (CU3), trío web, stateless | CERRADA 2026-12-13 (re-smoke V2/V3/V4 sobre f4b-1: PPE-104 verde Cumple 1340 ms; PPE-110 rojo No cumple missing Casco con EPP sin asignar 1 documentado; PPE-247 complementaria 1375 ms) |
| F4-4.2 | Video en vivo (CU1): getUserMedia + archivo de video + foto fija, session_id por corrida, alertas por flanco | CERRADA 2026-12-13 (W5, W6, W6r2 PASS; H30 con causa raíz y fix f4b-2; K1-K6 local PASS) |
| F4-4.3 | Histórico (CU2): tabla /incidencias, filtros, drawer con evidencia, CSV, ocultar+deshacer | CERRADA 2026-12-13 (X2, X3, X3r2, X5, X6 PASS; histórico 3 de 3 con registro de servidor intacto) |
| F4-4.4 | Polish: favicon inline, responsivo, plan B sin red | CERRADA 2026-12-13 (V5 a 375 px exactos, T1 claro 17.85/3.30/4.83, Y1 PASS; pulidos cosméticos pendientes: pastilla trunca conteo a 400 px, overflow-wrap de tabla de diagnóstico, indicador offline en pastilla) |
| F4 | Frontend web (foto, video en vivo, histórico) | CERRADA 2026-12-13 (59b3384; fix f4b-2 aplicado y verificado en local; confirmación live pendiente) |
| F5 | Pruebas con datos y video reales + métricas | CERRADA 2026-12-13 (f64a513; C1, C2, C4, C5 PASS; C3 FAIL documentado como H27; H28 y H29 firmados) |
| F6 | Reporte U4 + material + ensayo de demo | PENDIENTE (siguiente bloque tras confirmación live f4b-2) |

**Regla de oro conservada:** se despliega antes de tener el modelo definitivo.
F1 aseguró el criterio 3; F3 lo reforzó con la API completa en la nube (build f3-ses-1).

---

## 4. Decisiones técnicas firmadas

### 4.1 Heredadas de U1-U3 (NO se rediscuten)

- Recall prioritario sobre precisión para "sin EPP" (Doc. Maestro 3.3).
- RF2: detectar por separado casco, chaleco y guantes. No etiqueta única.
- Plataforma web responsiva primero. Sin app móvil nativa.
- Formulación multi-etiqueta: salida sigmoide, binary_crossentropy.
- Sin identificación biométrica (RNF4).

### 4.2 Unidad 4

- **D1 — Modelo final de dos etapas:** YOLOv8n fine-tuneado sobre las anotaciones YOLO del
  dataset (imgsz=640) + asociación geométrica EPP->persona. Justificación: Tabla 1 de U3,
  mediana de alto de guante 28.25 px a 160 px vs 113.00 px a 640 px. La detección a
  resolución nativa resuelve por diseño el problema de resolución.
- **D2 — La CNN de U3 NO se descarta:** queda como clasificador de escena (`/predict/scene`)
  y respaldo cuando no hay personas detectadas. Continuidad U1-U4 que premia la rúbrica.
- **D3 — RNN: NO se integra LSTM/GRU en la arquitectura.** Memoria temporal explícita en el
  backend: tracker por IoU + buffer circular (deque, TDA justificado en U1) + histéresis
  k-de-n cuadros. Tres argumentos: (a) no existen secuencias etiquetadas, una GRU no tendría
  señal de supervisión; (b) el parpadeo de un cuadro se resuelve a nivel de aplicación;
  (c) es auditable ante NOM-017-STPS-2001 ("3 de 5 cuadros" se explica, una caja negra no).
  Se MEDIRÁ la reducción de alertas por parpadeo con y sin histéresis: la ficha U4 evalúa la
  justificación, no la presencia de la capa. Medición realizada en F3-3.3 y F3-3.5 (ver 6.6):
  14 alertas crudas a 1 con histéresis (92.9 %); k-de-n cuenta violaciones en ventana,
  no consecutivas.
- **D4 — Un solo contenedor:** FastAPI + Uvicorn sirve API REST y frontend estático en el
  mismo origen (sin CORS, una URL). Frontend HTML + JS vanilla. Cámara en vivo con
  getUserMedia + canvas. (Tailwind por CDN retirado: ver D17.)
- **D5 — YOLO en producción con ONNX Runtime, no torch.** Extensión firmada en F2: la CNN de
  U3 también viaja en ONNX (`cnn_scene.onnx`); el contenedor no incluye TensorFlow.
- **D6 — Incidencias (RF4) en SQLite dentro del contenedor.** Limitación documentada: el FS
  de Render es efímero entre reinicios (confirmada empíricamente en F3 y reconfirmada en F5:
  las incidencias id=1 y id=2 de corridas anteriores desaparecen tras swaps). Firestore como
  opcional si el tiempo alcanza. No afirmar persistencia real sin haberla implementado.
- **D7 — Reformulada:** no hay min-instances que subir. El servicio free duerme tras ~15 min;
  regla operativa: despertarlo con una petición antes de capturas, pruebas o demo.
- **D8 — Histórica:** Hugging Face Spaces evaluado y descartado el 2026-12-09: su nivel
  gratuito ya no ejecuta Docker ni Gradio (solo Static). Evidencia pendiente de copiar a
  resultados_u4 (ver pendientes).
- **D9 — Plataforma final:** Render Web Service free sin método de pago. Build desde GitHub,
  runtime Docker, puerto por variable PORT. Plan B si hubiera exigido tarjeta:
  PythonAnywhere free con adaptador WSGI (a2wsgi). No fue necesario.
- **D10 — Entrenamiento oficial de YOLOv8n: LOCAL** en la RTX 4060 Laptop mediante Jupyter en
  VS Code. Colab queda como plan B documentado y como ruta de reproducción para integrantes
  sin GPU. El notebook detecta el dispositivo automáticamente.
- **D11 — Localizador de personas** (firmada 2026-12-12, motivada por H13): segunda etapa con
  YOLOv8n COCO original exportado a ONNX estático imgsz 320 (`models/yolo_person.onnx`),
  filtrado a clase 0, conf 0.25, corre siempre. Evidencia 2.4a: recall de cobertura 11/12
  valid y 3/3 test, latencia mediana 7.4 ms CPU, paridad H14 coords_rel 3.91e-06,
  scores_abs 3.41e-06, funcional 3/3, delta RSS 22.6 MB remedido (H15).
- **D12 — Calibración de umbrales por clase** adelantada de F3 a 2.4c (firmada 2026-12-12):
  selección SOLO sobre valid, max F1 objeto-level (IoU 0.5) sujeto a precisión >= 0.85
  (RNF2); empate mayor recall, luego menor conf. Resultado congelado: Gloves 0.20,
  Goggles 0.20, Hardhat 0.35, Safety Vest 0.25; iou_nms 0.45; conf_persona 0.25.
  Excepciones sin piso: Gloves y Goggles. Desviación RNF2 documentada para guantes:
  precisión plana 0.714-0.769 en toda la rejilla, meta >85 % inalcanzable con este detector
  en cualquier umbral. Test evaluado una sola vez con umbrales congelados. NO se mueven
  umbrales ante fallos de F5 (H27): el test ya se evaluó una vez.
- **D13 — Alineación del preprocesamiento de producción con cv2** (firmada 2026-12-12): el
  letterbox de OnnxDetector usa cv2.resize INTER_LINEAR + cv2.copyMakeBorder
  (BORDER_CONSTANT, 114) en lugar de PIL BILINEAR + np.pad. Motivación: la referencia 2.4c se
  computó con ultralytics (que usa cv2); con PIL, cinco imágenes diagnosticadas presentaban
  personas marginales (volteos de confianza 0.05-0.10 alrededor de conf_persona=0.25) en
  ambas direcciones, causando 13 discrepancias de conteo. Con cv2, 5/5 casos reproducen el
  CSV exacto sin mover ningún umbral congelado en D12. opencv-python-headless==5.1.0.95
  pineado en requirements.txt (el 5.1.0 de tres componentes no existe en PyPI; corregido
  en H20).
- **D14 — Sistema visual del frontend** (firmada 2026-12-12): azul institucional como color
  primario y naranja de alta visibilidad como acento, con modo oscuro de tres estados
  (auto/claro/oscuro) persistido en localStorage. El veredicto NO cambia: verde #16a34a y
  rojo #dc2626 (contrato V2/V3, RNF5). El lienzo es independiente del tema porque las cajas
  se dibujan sobre la fotografía. Contrastes medidos en la app: tema claro texto 17.85:1,
  veredicto 3.30 (verde) y 4.83 (rojo); tema oscuro texto 14.40:1, veredicto 5.15 y 3.51.
  Objetivos táctiles mínimos 44 px.
- **D15 — Traducción de etiquetas solo en presentación** (firmada 2026-12-12):
  Gloves->Guantes, Goggles->Lentes de seguridad, Hardhat->Casco, People->Persona,
  Safety Vest->Chaleco reflejante. El contrato de la API, los CSV de paridad, los umbrales
  D12 y las tablas del reporte conservan la ontología canónica del dataset. El nombre
  canónico queda accesible en el atributo title y en el JSON crudo del drawer, para
  trazabilidad ante preguntas.
- **D16 — Contrato de versión de frontend** (firmada 2026-12-12): marcador declarado en
  index.html (meta vigia-build), app.js (VERSION) y styles.css (cabecera), enlaces con `?v=`,
  vigía de arranque que hace visible el fallo si app.js no cargó, y criterio "Integridad de
  archivos" en el autodiagnóstico. Resuelve H26 sin depender de inspección manual de consola.
  Marcador vigente: f4b-1 commiteado; f4b-2 aplicado en local con commit pendiente.
- **D17 — Se retira Tailwind por CDN** (amenda D4 en ese punto, firmada 2026-12-12):
  styles.css resuelve layout y tema de forma autosuficiente. Motivos: elimina el warning de
  producción del Play CDN (consola limpia para V1), quita una dependencia de red de ~400 KB
  y habilita el plan B sin red de 4.4. El núcleo de D4 se conserva: un solo contenedor
  FastAPI+Uvicorn, mismo origen sin CORS, HTML+JS vanilla, cámara con getUserMedia+canvas.
- **D18 — Estrategia de demostración y material** (firmada 2026-12-13): la demostración en
  vivo usa la cámara de la laptop (CU1) como gancho, con laptop fija, buena luz y persona
  ocupando 70-80 % del alto del cuadro (compensa H28 en webcam horizontal). Narrativa que
  trabaja CON H27: entrada con casco y chaleco produce overlay "Falta Guantes" y UNA alerta
  (histéresis, fallo hacia el lado seguro); quitarse el casco agrega "Casco" al rótulo en
  vivo (RF2 por elemento); recolocarlo lo retira; se cierra con PPE-104 en Foto para el caso
  verde "Cumple" con guantes detectados (dato de dataset) y con el Histórico mostrando la
  incidencia y su evidencia. El video vertical propio (1080x1440) queda como material de
  apoyo y evidencia F5-C5. Los guantes en dato nuevo se presentan como limitación H27 con
  sus números, no se ocultan. Exposición y guion: responsabilidad del equipo (Rosa Karina y
  Lehidy), no del operador de sesiones.

---

## 5. Hallazgos documentados (material del reporte U4)

### 5.1 Exportación, entorno y toolchain (H1-H10)

- **H1 —** El SavedModel de U3 incluyó el bloque de aumento de datos (aumento_datos:
  RandomFlip, RandomRotation, RandomZoom, RandomContrast, RandomBrightness) dentro del grafo
  de servicio. En inferencia esas capas son identidad (verificado: diferencia 0.00e+00
  original vs podado), pero tf2onnx no tiene equivalente ONNX para StatelessRandomUniformV2
  ni ImageProjectiveTransformV3 y el primer ONNX convertido resultó INVALID_GRAPH.
  Corrección: poda del bloque, re-export del SavedModel de solo inferencia y reconversión.
  Verificación final: diferencia máxima TF vs ONNX 7.45e-06. cnn_scene.onnx pesa 8.53 MB
  contra 20.80 MB del .keras.
- **H2 —** TensorFlow 2.21 en Windows falla con FailedPreconditionError ("models is not a
  directory") al crear directorios anidados con ruta relativa bajo OneDrive. Regla:
  artefactos intermedios al temporal del SO con ruta absoluta; solo el ONNX final vive en
  el repo.
- **H3 —** Render inyecta PORT=10000; api/config.py lo lee con default 7860 solo para local.
- **H4 —** El aviso de pip sobre sse-starlette fue síntoma de instalar fuera del venv
  (Python global). Diagnosticado y corregido activando .venv antes de instalar.
- **H5 —** Capas del modelo U3, en orden: imagen_entrada, aumento_datos, normalizacion,
  mobilenetv2_1.00_160, gap, dropout_cabeza, presencia_epp. Entradas/salidas ONNX:
  imagen_entrada -> output_0.
- **H6 —** Evaluación de nube con evidencia: GCP descartado por verificación de pago en el
  alta (captura guardada); HF Spaces descartado por Docker/Gradio de pago (captura en chat,
  pendiente de guardar); Render confirmado sin método de pago. La narrativa de costo cero
  del proyecto queda sostenida con evidencia en los tres frentes.
- **H7 —** Kernel picker de VS Code vacío y aviso de intérprete inválido: causa raíz ENOENT
  de pet.exe (python-env-tools de ms-python.python 2026.10.0); el bin solo contenía
  ThirdPartyNotices.txt (instalación incompleta, sin evidencia de cuarentena: única
  detección de Defender del 27-nov sobre un zip ajeno al proyecto). Corregido con
  reinstalación limpia verificada (Test-Path de pet.exe True). Nota: la línea command de
  pyvenv.cfg muestra mojibake "PrÃ¡cticas" por consola CP850 leyendo UTF-8; cosmético, sin
  efecto funcional.
- **H8 —** pyyaml es dependencia transitiva de ultralytics y no estaba pineada en
  requirements-dev.txt: ModuleNotFoundError 'yaml' con kernel correcto. Instalada 6.0.4 y
  pineada; reconciliados onnx 1.23.2 y tf2onnx 1.17.0 (usados en 2.2/2.3d). onnxslim ausente
  deliberado: export con simplify=False para no instalar dependencias sin pin.
- **H9 —** ultralytics 8.4.231 no autodescarga stems locales: load_checkpoint solo descarga
  prefijos remotos; un nombre local ausente llega como FileNotFoundError hasta torch.load.
  Descarga explícita con attempt_download_asset (descargador oficial de la librería).
- **H10 —** El nombre canónico del activo COCO es yolov8n.pt; yolo8n.pt no existe en
  GITHUB_ASSETS_NAMES ni en los activos del release v8.4.0, y attempt_download_asset
  devuelve la ruta sin descargar para nombres desconocidos (fallo silencioso). El nombre
  incorrecto se introdujo en la CONFIG de 2.3a y se corrigió con evidencia de la lista de
  activos de la versión instalada.

### 5.2 Datos, calibración y calidad de GT (H11-H17)

- **H11 —** Desbalance de clases medido: Goggles 1 instancia en valid y 0 en test (no
  evaluable); People débil en valid (P 0.289) frente a Safety Vest (P 0.878). Propiedad del
  dataset, no fallo de entrenamiento; condiciona lectura de métricas y diseño de 2.4.
- **H12 —** API de Metric en ultralytics: box.map50 y box.map son escalares (medias); los
  arreglos por clase paralelos a ap_class_index son box.ap50 y box.ap (los que usa la tabla
  por clase del propio validador). Indexarlos como arreglos produce IndexError.
- **H13 —** People NO operativa en test: mAP50 0.008, mAP50-95 0.005; protocolo fijo TP 0/3
  con 1 FP. La asociación geométrica EPP->persona de D1 no puede depender de la clase People
  del fine-tune. Resuelto con D11 (localizador COCO de segunda etapa).
- **H14 —** Diferencia torch vs ORT de yolo_epp.onnx: absoluta global 1.02e-03, mayor que el
  7.45e-06 de 2.2 porque la salida mezcla coordenadas en px (0-640) con confianzas (0-1).
  Descomposición: coords_rel max 1.78e-06, scores_abs max 1.40e-06, paridad funcional 3/3.
  Desactivar optimizaciones de ORT NO reduce la diferencia (mismo orden, direcciones
  mixtas): la causa es orden de acumulación float32 de kernels CPU (oneDNN torch vs MLAS
  ORT) con variabilidad entre corridas; la predicción de reducción no se cumplió y se
  documenta. Aceptado bajo criterio preregistrado: scores_abs <=1e-4, coords_rel <=1e-5,
  paridad True.
- **H15 —** La medición de RSS de 2.4a v1 reportó 0.0 MB: llamada Win32
  GetProcessMemoryInfo sin prototipos ctypes (pseudo-handle truncado a 32 bits) y BOOL de
  retorno no chequeado; el criterio delta <=250 MB pasaba vacuamente. Corregido con
  prototipos explícitos y remedido en kernel fresco: base 1081.9 MB, con 3 sesiones
  1104.5 MB, delta 22.6 MB (coherente con la suma en disco de los artefactos añadidos,
  21.69 MB). Los absolutos son cota superior del kernel de desarrollo (incluye torch/CUDA);
  el RSS del contenedor en Render se midió en F3-3.4 (idle 73.8 / cargado 204.3 / delta
  130.5 MB), cerrando H15 con número de contenedor.
- **H16 —** La concordancia GT v1 de 2.4c era inválida: el lado GT comparaba índice int
  contra nombre str (ec == r), siempre falso, y gt_missing salía siempre las tres clases
  (2/14). Corregida en v2 con mapeo índice->nombre: 6/14 pre-calibración y 9/14 con D12.
  Causas residuales declaradas: detector_miss (recuperado por D12), gt_parcial (cajas GT
  people que excluyen EPP anotado, PPE-254 y PPE-672) y detector_fp no distinguible de
  omisión GT con este etiquetado.
- **H17 —** Omisión de anotación de Safety Vest en un subconjunto de imágenes: personas con
  chaleco naranja o amarillo-verde evidente sin fila GT de chaleco (PPE-12, PPE-170,
  PPE-202; sub-caso de ontología: chaqueta gris con bandas reflejantes en PPE-441). El
  detector fine-tuneado hereda la omisión: no produce caja de chaleco ni a conf 0.10
  (forense 2.4c-10). Los veredictos coinciden con el GT y difieren de la realidad visual;
  ningún umbral lo corrige porque no hay detección que recuperar. Auditoría visual del
  operador (2026-12-12): concordancia cruda 6/10 imágenes (9/13 personas), bajo el umbral
  preregistrado 0.80; ajustada excluyendo casos verificados como omisión GT: 10/10 sin
  errores geométricos. El instrumento de auditoría queda documentado como contaminado por
  calidad de GT para etiquetas ausentes; ambos números van al reporte. Mitigación
  (re-anotación o detector externo) fuera de alcance U4. Regla operativa de demo: elegir
  imágenes/video donde GT y visión coincidan, o presentar H17 como limitación conocida.
  Las 3 alucinaciones de casco en personas GT no portadoras no son distinguibles de la misma
  omisión de GT con este etiquetado; se reportan como no distinguibles. Nota F3-3.2: la CNN
  de escena HEREDA la misma omisión (PPE-12: Safety Vest 0.0198), evidencia de que H17 es
  propiedad del dataset, no del modelo.

### 5.3 Producción, despliegue y medición (H18-H26)

- **H18 —** cv2.imread en Windows con rutas que contienen caracteres no ASCII (la "a"
  acentuada de "Prácticas" bajo OneDrive) llega al decoder ANSI truncada ("Pr├ícticas" en el
  aviso de OpenCV) y devuelve None. No es reproducible en Linux (Render). Mitigación
  permanente: lectura por bytes + cv2.imdecode; nunca se usa cv2.imread con ruta. Aplicada
  en diagnostico_resize.py y en api/inference/onnx_runner.py::decode_bytes_to_bgr.
- **H19 —** Paridad funcional del postproceso ONNX puro limitada por el interpolador de
  redimensionado: PIL BILINEAR vs cv2 INTER_LINEAR generan diferencias sub-píxel en el
  tensor de entrada que se propagan a las confianzas finales en ±0.05-0.10. Con PIL se
  observan falsos positivos y negativos marginales (personas con confianza entre 0.25 y
  0.35) en direcciones opuestas. La referencia 2.4c se computó con ultralytics (cv2), por lo
  que el pipeline de producción usa cv2 (D13) para reproducirla fielmente sin tocar los
  umbrales congelados D12.
- **H20 —** El pin de producción de OpenCV se escribió con cv2.version (5.1.0, tres
  componentes) en lugar de la versión de distribución de cuatro componentes.
  opencv-python-headless==5.1.0 no existe en PyPI (404); la versión válida es 5.1.0.95 con
  wheels cp37-abi3 manylinux x86_64 (compatibles cp313). Con el pin inválido el build de
  Render falló y el servicio conservó el deploy anterior (esqueleto F1): openapi.json solo
  listaba /health y los POST a /predict/* respondían 405 desde el montaje StaticFiles.
  Fallo silencioso desde fuera porque /health sigue 200 (VERSION_API constante). Corregido
  a ==5.1.0.95 (commit 350d9d0); lección: pinear por versión de distribución (pip show), no
  por cv2.version.
- **H21 —** El Dockerfile de F1 hacía COPY selectivo de api/ y web/ (escrito cuando no
  existían modelos en el repo). Al integrar F3, /predict/frame y /predict/scene respondían
  500 en Render y 200 en local: la decodificación cv2 pasaba y la carga de sesiones ONNX
  fallaba por archivo inexistente. Los modelos sí estaban en Git (git ls-files models) y
  .dockerignore no excluía los .onnx; faltaba COPY models/. Corregido agregando la línea
  (commit f3f54dc); lección: copiar al contenedor el inventario de artefactos que el código
  lee en runtime, no el esqueleto inicial.
- **H22 —** En Render free (0.1 CPU, cuota CFS) los pools de hilos por defecto de ONNX
  Runtime y OpenCV se sobre-suscriben y se throttlean en ráfagas: /predict/frame en régimen
  mediana 6698 ms, fuera de RNF1 (video <=2-3 s). Fix sin tocar modelos ni umbrales:
  intra_op_num_threads=1, inter_op_num_threads=1, session.intra_op.allow_spinning=0 y
  cv2.setNumThreads(1). Régimen pasa a mediana 1194 ms (rango 1098-1200), 5.6x más rápido,
  cumple RNF1 (commit 8cc026e). Paridad local preservada 121/121. Tradeoff: en local de 16
  hilos un hilo es más lento (112.0 vs 68.7 ms mediana), aceptable. Lección: bajo cuota CFS
  estrecha, un hilo por sesión rinde más que muchos hilos throttled.
- **H23 —** Las pruebas contra un servicio con estado en memoria (tracker por sesión) deben
  aislar sesiones por corrida (IDs únicos) o reiniciar el proceso entre corridas. La
  batería F3-3.5 v1 reusó session_ids fijos ("ses-sostenida" etc.) y una segunda corrida
  contra el mismo uvicorn heredó t.confirmed=True y la ventana llena de la primera; el
  flanco de subida no se disparó y C1 marcó FAIL sin defecto en el código. Análogo a H15
  (criterio que pasaba vacuamente): aquí la prueba fallaba/pasaba por estado residual, no
  por lógica. Corregido con run_id UUID por corrida; el caso de frontera (3 violaciones
  alternadas en ventana de 5) documenta además que k-de-n cuenta violaciones en ventana, no
  consecutivas, significado literal de "3 de 5 cuadros" (D3).
- **H24 —** BUILD_TAG es constante en api/config.py: un commit que solo toca web/ no lo
  cambia, de modo que /health no distingue el deploy de frontend. Evidencia: build f3-ses-1
  antes (672f040) y después (487a518) del push, mientras /app.js pasó de inexistente en F1 a
  200 con contenido de F4-4.1. Mitigación adoptada (D16): marcador de versión propio del
  frontend más criterio de integridad index/app/css, en lugar de subir el tag del backend.
  El tag f3-ses-1 sigue siendo correcto porque el backend no cambió.
- **H25 —** Comparar SHA256 crudo del archivo servido contra el working tree de Windows
  produce un falso positivo de "deploy distinto". Evidencia: git ls-files --eol web/
  devuelve i/lf w/crlf en los tres archivos y core.autocrlf=true; los deltas de bytes contra
  el blob en 487a518 son app.js 6187-6032=155, index.html 2903-2849=54, styles.css
  1210-1186=24, iguales al número de saltos de línea de cada archivo. Causa: CRLF en el
  working tree contra LF en el blob y en el contenedor Linux. Regla: verificar identidad
  por marcador de contenido o normalizando EOL, nunca por hash crudo entre plataformas.
- **H26 —** Reemplazo parcial de archivos: el deploy sirvió index.html nuevo con app.js y
  styles.css viejos. Síntoma: TypeError "Cannot read properties of null (reading
  addEventListener)" en app.js:155, porque el botón pasó de id=analyze a id=btnAnalyze, y
  página sin estilos. El fallo era silencioso para el operador (página en negro sin
  explicación). Corrección estructural (D16): ?v= en los enlaces, vigía de arranque con
  mensaje visible, y criterio de integridad. Lección: un frontend multi-archivo necesita un
  contrato de versión entre archivos y un modo de fallo visible, no solo disciplina de
  pegado. Nota: el criterio V5 de objetivos táctiles detectó además 40 px en la primera
  medición (FAIL real, corregido a 44 px), evidencia de que la preregistración no era vacua.

### 5.4 Datos nuevos, video y frontend (H27-H30)

- **H27 — Desplazamiento de dominio en la clase Gloves sobre datos nuevos** (F5,
  2026-12-13). Sobre 12 fotografías propias fuera del dataset, el veredicto no reportó
  guantes en 10 de 10 casos con guantes presentes (concordancia guantes 2/12, veredicto
  8/12; F5-C3 FAIL). Barrido forense de confianza (diagnostico_f5_guantes.py, sin tocar
  producción): a conf 0.20 (umbral congelado D12) solo 2/12 encienden Gloves; a 0.10, 2/12;
  a 0.05, 6/12; a 0.01, 9/12. Descomposición de los 10 fallos: (a) colapso de confianza
  fuera de distribución en ~5-6 imágenes, con cajas de guante geométricamente presentes
  pero conf 0.0536-0.0818, tres a cuatro veces bajo el umbral; (b) miss total en 3 imágenes
  (sin caja a ninguna confianza); (c) un caso de asociación (img_010): guante detectado a
  conf 0.3042 pero no asignado a la persona (unassigned_epp=1), por lo que el veredicto lo
  dio por faltante pese a cruzar el umbral; (d) un falso positivo en mano desnuda (img_011,
  conf 0.3003) que la asociación descartó, salvando el veredicto. La hipótesis de escala
  queda descartada con medición: altos de caja de guante a conf 0.05 entre 130.1 y 346.8 px
  canónicos (65-173 px en el tensor 640), comparables o mayores que la mediana del dataset
  (113 px, Tabla 1 U3); el fallo es de confianza de clase, no de localización ni de tamaño.
  Causa probable: apariencia de guante fuera de la distribución del fine-tune (guante de
  nitrilo azul marino con puño blanco, encuadre de cuerpo completo, luz de exterior).
  Corroboración: con las manos levantadas sosteniendo el casco (guantes grandes y contra
  fondo contrastado) la clase SÍ cruza el umbral en cuadros de transición del video (H29).
  No se mueve ningún umbral D12 (congelados, test evaluado una sola vez) ni se modifica la
  asociación cerca de la entrega (riesgo de regresión sobre la paridad 121/121 de F3-3.1).
  Mitigación (aumentar o re-entrenar con guantes propios) fuera de alcance U4, mismo
  tratamiento que H17. Regla operativa de demo (D18): para dato nuevo apoyarse en casco y
  chaleco (9/12 y 10/12) y presentar guantes como limitación conocida con estos números;
  para guantes positivos usar imágenes del dataset (PPE-104/PPE-110, criterios V2/V3).
- **H28 — Degradación de detección en la ruta de video por encuadre horizontal** (F5,
  2026-12-13). En la fuente "archivo de video" de 1280 px de ancho, el letterbox a 640 queda
  limitado por el ancho (r=0.5), de modo que una persona de ~646-674 px de alto en el cuadro
  enviado llega a ~323-337 px en el tensor, contra ~548-623 px de las fotografías verticales
  de F5 (personas de 1095-1246 px en marco 960x1280). Con esa escala reducida más la suavidad
  por cuadro del codec H.264, los cuadros base del video (persona con EPP completo) se
  leyeron como no compliant: corrida horizontal 1 missing [Gloves] (coherente con H27);
  corrida horizontal 2 missing [Gloves, Hardhat, Safety Vest]. Mitigación validada:
  re-encuadre vertical 1080x1440 en editor gratuito; en la corrida vertical la caja de
  persona midió 1122 px en marco 960x1280 (~561 px en tensor), dentro del rango donde casco
  y chaleco operan. Lección: en video, el encuadre (fracción del cuadro que ocupa la
  persona) importa tanto como la resolución del archivo; el letterbox limitado por el ancho
  recorta a la mitad la resolución efectiva en horizontal. No se mueven umbrales ni
  asociación.
- **H29 — Vacilación de veredicto por cuadro en transiciones y con cámara en mano** (F5,
  2026-12-13). En el video vertical (1080x1440, persona ~88 % del alto del cuadro), los
  veredictos por elemento variaron según el momento: (a) manos en la cabeza sosteniendo el
  casco: el casco queda fuera de la caja de persona y no se asigna (falta Hardhat correcto),
  los brazos ocultan el frente del chaleco (falta Safety Vest) y los guantes levantados sí
  cruzan el umbral (presentes); (b) casco en el suelo y brazos abajo: veredicto coherente
  [Hardhat, Gloves] con chaleco presente; (c) al recolocarse el casco con cámara en mano:
  veredicto [Gloves, Hardhat, Safety Vest] pese a casco puesto, por desenfoque de movimiento
  y cambio de encuadre del pulso del operador. Los guantes a los costados no se detectan en
  ningún segmento (H27). Conclusión: la ruta de video sirve para monitoreo y alertas, pero
  los cuadros de transición y los cuadros con cámara en mano no son representativos del
  estado real de EPP; para demostración se requiere cámara fija y segmentos quietos (D18).
  El contraste parpadeo-contra-sostenido sigue respaldado por las baterías F3-3.3 y F3-3.5,
  no por este video. La máquina de flanco e histéresis se comportó correctamente en todas
  las corridas (una alerta por pista, pista estable, sin spam en 5 cuadros). No se mueven
  umbrales D12 ni asociación.
- **H30 — Carrera propia en el arranque de cámara** (cerrada 2026-12-13, fix f4b-2).
  begin() llamaba stop() después de que startCam asignara el stream nuevo a S.video.stream
  y a #cam.srcObject; stop() detenía las pistas recién adquiridas y pausaba/limpiaba el
  elemento: foco que enciende y apaga, lienzo negro con contador subiendo (sample() no
  verifica vida de pista) y AbortError de v.play() interrumpido. Aislamiento: Cámara de
  Windows y página neutra WebRTC estables (E1, E2), InPrivate igual (E3), sin handler de
  visibilitychange; lectura solo-lectura de líneas 169-221 confirma el mecanismo. Fix:
  startCam detiene la sesión previa antes de adquirir, asigna el stream después del paro,
  reproduce y llama begin(el, label, true) con bandera noStop; catch con stop(). K1-K6 local
  PASS (K1: 108 cuadros, lienzo vivo, overlay, dos alertas por flanco, 139 ms local).
  Marcadores f4b-2 en trío y ?v= (D16). Confirmación live pendiente del deploy.

---

## 6. Inventario de artefactos

### 6.1 En el repo (Git)

- **API y despliegue:** api/config.py (incluye BUILD_TAG para detectar live sin ambigüedad),
  api/main.py (/health con build+rss_mb+active_sessions+incidents_total, /predict/frame,
  /predict/scene, /incidencias, /incidencias/{id}/evidencia, montaje de estáticos),
  api/inference/__init__.py, api/logic/__init__.py, api/store/__init__.py, api/__init__.py,
  Dockerfile (con COPY models/), .dockerignore, requirements.txt (producción, sin
  TensorFlow, con opencv-python-headless==5.1.0.95), requirements-dev.txt (entrenamiento,
  reconciliado con pyyaml/onnx/tf2onnx pineados), check_env.py, check_onnx.py,
  export_cnn_onnx.py, PROYECTO.md, .gitkeep en docs/notebooks/training.
- **Inferencia:** api/inference/onnx_runner.py (postproceso ONNX puro con cv2, decode
  bytes->BGR, letterbox INTER_LINEAR, NMS por clase, pin de hilos H22),
  api/inference/pipeline.py (dos etapas + asociación, carga perezosa con candado),
  api/inference/scene_classifier.py (cnn_scene.onnx NHWC, normalización en el grafo),
  api/inference/sessions.py (tracker por session_id, tope 32, idle 600 s, encode_jpeg).
- **Lógica:** api/logic/association.py (funciones puras stdlib, 12/12 auto-pruebas),
  api/logic/tracker.py (IoU voraz, deque, histéresis k-de-n, alerta por flanco, stdlib).
- **Store:** api/store/incidents.py (SQLite portable tempfile + WAL, init/insert/list/get/
  count, evidencia JPEG BLOB).
- **Pruebas y baterías:** test_f3_parity.py (paridad 2.4c, criterios C1-C5),
  test_f3_scene_parity.py (paridad TF-ONNX scene, C1-C3), test_f3_tracker.py (batería
  sintética D3, C1-C6), test_f3_sessions.py (sesiones + SQLite, C1-C4 con run_id),
  diagnostico_resize.py y diagnostico_personas.py (baterías forenses F3-3.1),
  diagnostico_f5_guantes.py (barrido forense de confianza Gloves sobre canónicas F5, H27).
- **Modelos y contratos:** models/config_despliegue.json, models/cnn_scene.onnx
  (8,944,633 B, verificado), models/yolo_epp.onnx (12,750,257 B, verificado H14),
  models/yolo_config.json (contrato de producción, aceptado=True, umbrales D12),
  models/yolo_person.onnx (12,698,162 B), models/person_config.json.
- **Frontend:** web/index.html (marcado semántico, bootstrap de tema embebido pre-paint,
  favicon inline data-URI, vigía de arranque), web/app.js (CU3 foto stateless con imagen
  canónica <=1280 px JPEG q=0.9 compartida entre POST y overlay; CU1 video con getUserMedia,
  archivo de video y foto fija, session_id único por corrida, alertas por flanco, latencia
  por cuadro; CU2 histórico con búsqueda, filtros, orden, selección múltiple, CSV, drawer
  con evidencia y ocultar+deshacer local; respaldo de escena D2 vía /predict/scene;
  autodiagnóstico V1/V5/V6/V7/T1/T2 e integridad con exportación JSON; preferencias
  persistidas; sonido de alerta con mute visible), web/styles.css (sistema visual D14, dos
  temas, barras de desplazamiento propias, objetivos táctiles 44 px, movimiento reducido).
  Sin Tailwind CDN (D17). Marcador commiteado: f4b-1; f4b-2 (fix H30) aplicado en local,
  commit pendiente.
- **Notebooks:** training/train_yolo.ipynb (con salidas), training/person_stage.ipynb
  (con salidas).
- **Evidencias:** resultados_u4/evidencia_alta_gcp_requerimiento_pago.png,
  resultados_u4/yolo_train_v1/ (args.yaml, results.csv, results.png),
  resultados_u4/yolo_test_v1/ (per_class_test_conf05.csv, metrics_test.json,
  confusion_matrix.png, BoxPR_curve.png), resultados_u4/person_stage_v1/metrics.json,
  resultados_u4/association_v1/ (veredictos_personas.csv, veredictos_personas_d12.csv,
  resumen.json, resumen_d12.json, concordancia_gt.json, concordancia_gt_d12.json,
  calibracion_valid.json, descomposicion_veredictos.json, auditoria/ 10 overlays pre-D12,
  auditoria_d12/ 10 overlays D12, diagnostico/ 4 overlays),
  resultados_u4/f4_4_1/ (health_00/01/02.json, app_remoto_487a518_lf.js, ppe110_remote.json,
  v6_stateless_control.json, evidencia_f4b1_400px.json renombrada a
  evidencia_f4b1_400_claro..json, evidencia_f4b1_1689_oscuro.json,
  evidencia_f4b1_1697_oscuro_r1.json, evidencia_f4b1_375px_claro.json,
  captura_y1_offline_foto.png, captura_y1_offline_historico.png y 15 capturas con nombre
  genérico "Captura de pantalla 2026-12-12 ..." commiteadas en 59b3384
  [PENDIENTE: identificar/renombrar y confirmar cobertura de la evidencia 40 px FAIL y
  capturas V1-V4]),
  resultados_u4/f5_reales/ (ground_truth.csv, resultados_f5.csv, canonical/ 12 jpg,
  resp_*.json 12, forense_guantes.json; [PENDIENTE: video_metadata.txt]),
  resultados_u4/f4_4_2/ ([PENDIENTE: evidencia_f4b2_local.json del export K4 y capturas
  K1/K5 por guardar]).
- **Documentación:** docs/arquitectura.md (commiteada en f64a513): endpoints con formatos de
  solicitud/respuesta, recursos medidos, limitaciones D6/D7/H22/H17/RNF4, plan B de demo.

### 6.2 Fuera de Git (pesados o ignorados)

- models/cnn_final.keras (21,813,905 B), data/train|valid|test + data.yaml (1124/60/20) y
  sus labels.cache generados por ultralytics, models/saved_model_final/ (U3, origen de la
  conversión ONNX).
- Corridas y pesos de YOLO (best.pt, last.pt, runs completos) en
  C:\Users\marad\AppData\Local\Temp\vigia_yolo (H2).
- La BD local de incidencias vive en %TEMP%\vigia_incidencias.db (portable, D6); en Render
  en /tmp/vigia_incidencias.db (efímera).
- Originales de cámara F5 y video: carpeta hermana "..\Fotos - muestras" (13 jpg originales
  + video horizontal 62,859,406 B, SHA256
  5252F60CC50A5A278D3B43DBF81A3E337612630232651A78848282139245EBC9, y el re-export vertical
  1080x1440 usado en la corrida F5-C5 [PENDIENTE: SHA256 y duración del vertical]).
- En Git solo quedan las versiones canónicas ligeras (6.1). "copiador de rutas
  (ignorar).md": resuelto, fuera del índice y cubierto por .gitignore (38dfdd6).

### 6.3 Por generar

- notebooks/U4A3_proyecto.ipynb (paralelo, espejo de baterías F5 y métricas, no resumen de
  memoria); docs/U4A3.22ISC006.pdf (reporte final contra lista de cotejo); material de apoyo
  y guion de demo (equipo).
- video_metadata.txt; export K4 y capturas K1/K5 en resultados_u4/f4_4_2/; identificación
  de las capturas genéricas de 59b3384.
- Los endpoints /predict/frame, /predict/scene, /incidencias, el tracker por IoU, la
  histéresis k-de-n y el SQLite de incidencias (F3) ya están generados y verificados en
  local y en la nube.

### 6.4 Nota de unidades

Los logs de ultralytics/TF reportan MiB etiquetados como MB; el inventario usa bytes
(cnn_scene 8,944,633 B = 8.53 MiB; yolo_epp 12,750,257 B = 12.16 MiB; yolo_person
12,698,162 B = 12.11 MiB).

### 6.5 Métricas de referencia U3 (test, 20 imágenes, umbral 0.5)

Gloves P 1.0000 R 0.8333 F1 0.9091 (soporte 6) | Goggles F1 0.0000 (soporte 0, no evaluable)
| Hardhat P 0.7333 R 0.8462 F1 0.7857 (13) | People F1 0.0000 (2) | Safety Vest P 0.8889
R 0.8000 F1 0.8421 (10). Micro: P 0.8276 R 0.7742 F1 0.8000. Validación post fine-tuning:
val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018. Latencia CPU lote=1: 92.8 ms; extremo a
extremo 97.1 ms.

### 6.6 Métricas U4 acumuladas

- Build Render clone-a-live: 36 s (2026-12-09). pip install en build: 13 s.
- Diferencia TF vs ONNX (cnn_scene): 7.45e-06. Poda de aumento: 0.00e+00.
- Entrenamiento YOLOv8n: 38/50 épocas, early stopping patience 10, mejor época 28, fitness
  0.3275, 5.7 min medidos, batch 16, imgsz 640, semilla 42, SGD lr0 0.01.
- Validación best.pt: P 0.5111 R 0.6283 mAP50 0.5414 mAP50-95 0.3046.
- Test ultralytics (máximo F1 por clase): P 0.9337 R 0.5659 mAP50 0.6663 mAP50-95 0.3954.
- Test protocolo fijo (conf 0.5, IoU 0.5, nivel objeto): micro P 0.7250 R 0.6591 F1 0.6905
  (TP 29, FP 11, FN 15); macro F1 4 clases evaluables 0.5653; macro 5 clases (Goggles=0,
  convención U3) 0.4522 vs 0.5074 de U3. Por clase: Gloves 1.000/0.900/0.947 (10); Hardhat
  0.579/0.733/0.647 (15); People 0.000/0.000/0.000 (3); Safety Vest 0.818/0.562/0.667 (16);
  Goggles n/a (0). Comparación completa en celda 8 del notebook.
- Verificación ONNX YOLO: aceptado bajo criterio H14 (ver sección 5).
- Etapa persona (2.4a): recall cobertura 11/12 valid, 3/3 test; latencia 7.4 ms (320) y
  28.2 ms (640); delta RSS 22.6 MB.
- Asociación (2.4c): 121 personas en 71/80 imágenes; cumplidas 4 con D12 vs composición GT
  con techo 1/15; descomposición GT-matchable con D12: chaleco miss 0 y guantes miss 0
  (antes 3 y 1); concordancia GT 9/14 con D12 (6/14 pre-calibración); auditoría cruda 6/10,
  ajustada 10/10 (H17).
- F3-3.1: paridad 121/121 (C1 conteo 121 personas y 9 imágenes en cero, C2 IoU >=0.99, C3
  veredicto exacto, C4 19 EPP no asignadas); latencia mediana en proceso 68.7 ms; humo HTTP
  local PPE-104 con veredicto exacto, 291 ms primera llamada. cv2 headless pineado (D13, pin
  corregido en H20).
- F3-3.2: paridad TF vs ONNX mismo tensor 9.83e-07 (C1), cinco probabilidades en [0,1] (C2),
  latencia mediana ORT 2.0 ms (C3). Observaciones: PPE-12 reproduce la omisión H17 en la CNN
  de escena (Safety Vest 0.0198); PPE-110 diverge escena vs persona (limitación 9.1.1 de
  U3), justifica D1 primaria y D2 respaldo.
- F3-3.3 (D3): secuencia sintética de 40 cuadros con parpadeo y bloque sostenido: alertas
  crudas 14, con histéresis k=3/n=5 una sola (reducción 92.9 %). Una pista en 40 cuadros;
  confirmación en cuadro 11 en secuencia mixta (el parpadeo del cuadro 7 sigue en la ventana
  7..11) y en cuadro 12 con ventana limpia (latencia k=3); expiración de pista tras 6
  cuadros vacíos (max_age=5); módulo solo stdlib. Incidente de expectativa: C3 v1
  preregistrada en cuadro 12 omitió el parpadeo 7 dentro de la ventana; corregida con
  derivación explícita y control de ventana limpia, sin tocar el código.
- F3-3.4 (H22, cierre H15): régimen remoto /predict/frame multi-hilo 6698 ms -> un hilo
  mediana 1194 ms (1098-1200), 5.6x; primera llamada con carga 1997 ms. RSS contenedor
  Render: idle 73.8 MB, cargado 204.3 MB, delta 130.5 MB, headroom 307.7 MB sobre 512. H15
  queda cerrado con número de contenedor. Paridad local post-pin 121/121; mediana local
  post-pin 112.0 ms.
- F3-3.5 (D3, D6, RF4): medición de histéresis sobre secuencias reales de dos imágenes del
  dataset (PPE-104 compliant, PPE-110 no compliant, IoU entre cajas de persona ~0.75 => una
  sola pista, sin escisión): sostenida 5 cuadros -> 1 alerta en frame 2; compliant 5 -> 0;
  parpadeo aislado (1 violación en 5) -> 0; frontera (3 violaciones alternadas en 5) -> 1
  alerta en frame 4. SQLite: insert/list/get/count con evidencia JPEG (155073 bytes en
  PPE-110). Persistencia local en %TEMP% (acumula ids entre corridas) vs efímera en /tmp de
  Render (D6). RSS local con sesiones: sin explosión; tope 32 e idle 600 s en código.
- Evidencia remota F3 (build f3-ses-1, commit 672f040): /health rss_mb=86.0 idle,
  active_sessions e incidents_total operativos; /predict/frame con session_id 3 cuadros no
  compliant -> 1 alerta frame 2 missing [Hardhat]; /incidencias 1 item;
  /incidencias/{id}/evidencia 200 image/jpeg 155073 B; stateless PPE-104 veredicto exacto
  (compliant true, Gloves/Hardhat/Safety Vest, alerts []); bbox remoto de persona PPE-110
  [3.19,156.09,572.04,636.56] coincide con CSV [3.1893,156.0894,572.0444,636.5569]
  redondeado (paridad de veredictos también en la nube). D6 confirmada empíricamente: la
  incidencia id=1 de la corrida anterior desapareció tras el swap de deploy (h0
  incidents_total=0).
- F4 frontend (f4b-1): evidencia exportada in-page en viewport 400 px (Edge 159, UA Android
  Pixel 10): 14 criterios PASS, integridad index/app/css f4b-1/f4b-1/cargado, V1 consola 0
  errores, V5 sin scroll 400 <=400 y táctiles 44 px (tras FAIL de 40 px en el build previo,
  corregido), T1 oscuro texto 14.40:1 y veredicto 5.15/3.51, V7 favicon data-URI, T2
  preferencias persistidas. V6 no vacuo reproducido tres veces con testigo de RSS
  (191.5->195.7->196.6; 84.6->214.8->215.8; 79.8->209.2->210.4), deltas de sesiones e
  incidencias +1/+1 y alerts [0,0,1] en las tres. V2/V3/V4 verificados sobre el build
  487a518 (caja verde PPE-104 con present Gloves/Hardhat/Safety Vest; caja roja PPE-110 con
  missing Hardhat; frame 1.94 s primera llamada y 1.26 s régimen).
- Cierre de verificación F4 (2026-12-13, commit 59b3384): re-smoke V2/V3/V4 sobre f4b-1
  (PPE-104 verde Cumple 1340 ms; PPE-110 rojo No cumple missing Casco, EPP sin asignar 1 por
  mecanismo H29a; PPE-247 complementaria 1375 ms); V5 a 375 px exactos y T1 claro
  (17.85/3.30/4.83) con JSON exportado; W5 (Detener libera fuente, sin POST frame) y W6/W6r2
  con fuente archivo de video (muestreo cesa con pestaña oculta, sesión marcada detenida al
  regresar, consistente en dos corridas); X2/X3/X3r2/X5/X6 (histórico 3 de 3, una GET
  incidencias?limit=200 por entrada, acciones locales no mutan servidor); Y1 offline
  (consola 5 errores = 5 peticiones fallidas, mensajes visibles en foto e histórico,
  recuperación automática sin recarga). Corridas con FAIL de protocolo documentadas como
  ronda 1 (T2 sin cambio de tema; V6.2 [0,0,0] con foto compliant cargada o servicio frío).
- F5 datos nuevos (2026-12-13): 12 fotografías propias + 1 de dos personas + video, fuera
  del dataset, con ground truth por observación directa fijado ANTES de correr el modelo
  (F5-C2 PASS) y consentimiento documentado del menor que aparece (uso académico, sin
  biometría RNF4). Concordancia por elemento: casco 9/12 (recall donde presente 5/8,
  especificidad donde ausente 4/4), chaleco 10/12 (8/10 y 2/2), guantes 2/12 (0/10 y 2/2),
  veredicto 8/12; F5-C3 FAIL, diagnosticado como H27. Encuadre de seguridad: cero "cumple"
  falsos en las doce; recall de "sin EPP" 8/8 = 1.000, precisión 8/12 = 0.667 (el error
  caro, el falso negativo, no ocurrió). Latencia foto en Render: 12/12 ok, primera llamada
  2518 ms con carga de modelos, régimen n=11 mediana 1322 ms max 1508 ms (F5-C4 PASS,
  reproduce los 1194 ms de F3-3.4 con payload mayor 960x1280). Video vertical 1080x1440
  ~60 s: 1 alerta (id=3) pista 0 cuadro 3, histórico con evidencia y JSON crudo canónico
  (F5-C5 PASS); W1 sesión única por corrida PASS, W2 cuadros monótonos PASS, W3 1283 ms
  PASS, W4 PASS en letra con espíritu abierto (H27/H29).
- Fix f4b-2 (H30, local): K1 108 cuadros con lienzo vivo, overlay y dos alertas por flanco
  (incidencias 13 y 14), 139 ms local; K2-K6 PASS reportados in-page; marcadores 6/2/1
  reemplazos f4b-1->f4b-2 sin residuo. Incidencia 18 (video, pista 0, cuadro 3, missing
  [Gloves], bbox persona [273.2,197.87,684.79,1279.84] ~1082 px en marco 1280, ~541 px en
  tensor) registrada como H27 en dirección segura y narrativa D18, no como acierto de
  ground truth. Confirmación live pendiente.

---

## 7. Rúbrica U4 (40 pts, mínimo 28) y fase que la responde

| # | Criterio | Pts | Fase que lo responde |
|---|---|---|---|
| 1 | Entrega puntual del proyecto completo | 2 | F6 |
| 2 | Modelo final integrado (+ RNN si aplica) | 4 | F2, F3 cerradas: D1+D11+D12+D13 dos etapas; D3 memoria temporal explícita medida; D2 CNN integrada; sin LSTM/GRU justificado |
| 3 | Modelo/API desplegado en la nube | 5 | F1, F3 cerradas: API completa live build f3-ses-1 |
| 4 | Arquitectura de despliegue documentada | 3 | docs/arquitectura.md commiteada en f64a513 |
| 5 | Aplicación web/móvil funcional | 5 | F4 CERRADA (59b3384); fix f4b-2 local verificado, live pendiente |
| 6 | Probado con datos reales o nuevos | 3 | F5 CERRADA: C1, C2, C4, C5 PASS; C3 FAIL documentado como H27 con causa y mitigación futura |
| 7 | Material de apoyo preparado | 3 | F6 (video vertical propio y foto de dos personas listos; guion del equipo) |
| 8 | Demostración en vivo del sistema | 4 | F6 (D18: cámara en vivo como gancho tras fix H30; plan B video y foto) |
| 9 | Expone con claridad el proyecto | 3 | F6 (equipo) |
| 10 | Responde con dominio a preguntas | 3 | F6 (H17/H27/H28/H29/H30 y D3 son el material de dominio) |
| 11 | Trabajo en equipo consistente | 5 | Transversal (roles U4 pendientes de definir) |

---

## 8. Reglas del agente

### 8.1 Tono y idioma

- Tono académico objetivo. CERO emojis en reportes, documentación y código; emojis
  permitidos solo en la conversación de chat.
- Español técnico latinoamericano, sin relleno.

### 8.2 Entorno y comandos

- PowerShell: `;` no `&&`. Rutas con espacios entre comillas.
- Verificar cwd con Get-Location antes de comandos con rutas relativas (cinco incidentes:
  instalación de pyyaml, tres listados de evidencia y activos F5 fuera del repo). El
  terminal integrado puede abrir en training/ o en la carpeta hermana y no en la raíz del
  repo; activar el venv no cambia el cwd.
- Artefactos intermedios al temporal del SO, nunca al repo (H2). Evidencia ligera y
  reproducible SÍ va al repo (versiones canónicas exactas que vio el modelo, JSON, CSV);
  originales pesados y video quedan fuera con ruta y SHA256 documentados.
- Solo herramientas gratuitas o nivel gratuito. Nada de pago.

### 8.3 Medición y criterios

- No inventar cifras: toda métrica sale de una ejecución real o se marca `[PENDIENTE]`.
- Criterios de aceptación se preregistran ANTES de ver los números; si un criterio falla,
  se investiga con batería forense, no se mueve el umbral a posteriori (H27: barrido de
  confianza en vez de tocar D12).
- Pruebas contra servicios con estado en memoria (tracker, sesiones): aislar sesiones por
  corrida con IDs únicos (run_id) o reiniciar el proceso entre corridas; de lo contrario el
  flanco de subida no se dispara y la prueba falla vacuamente por estado residual (H23).
- Ante un error raro: batería de reconocimiento (comandos de diagnóstico) antes de acumular
  fixes a ciegas.
- Todo control accionable mide al menos 44 px de alto (V5). El criterio se preregistra antes
  de medir y, si falla, se corrige el código, no el umbral.
- Video de demostración y material: encuadre vertical o persona ocupando >=70-80 % del alto
  del cuadro y cámara fija (H28, H29); los cuadros de transición y con cámara en mano no
  son representativos del estado real de EPP y no se usan como evidencia de veredicto.

### 8.4 Deploy e identidad

- No medir durante el swap de deploy de Render: una petición que cae entre el proceso viejo
  y el nuevo muere con conexión cortada y Measure-Command reporta un número inválido
  (observado en F3-3.4/3.5). Confirmar el campo build de /health antes de cronometrar; usar
  ok/ms por llamada para descartar lecturas inválidas.
- Pinear dependencias por versión de distribución (pip show), no por el atributo de versión
  del núcleo (cv2.version), que puede tener menos componentes y no existir en PyPI (H20).
- Verificar el inventario de artefactos que el código lee en runtime contra el Dockerfile
  antes de dar por bueno un deploy (H21): COPY selectivo de F1 dejó modelos fuera de la
  imagen.
- La identidad de un deploy de frontend se verifica por marcador de versión y criterio de
  integridad index/app/css, no por SHA256 crudo contra el working tree de Windows (H25) ni
  por el BUILD_TAG del backend (H24). Al cambiar el frontend, subir el marcador ?v= en los
  tres archivos en el mismo commit (H26).
- La verificación funcional se ejecuta in-page en la pestaña Diagnóstico y se exporta como
  JSON. Sustituye a los snippets de consola, que fallaron tres veces: ruta de archivo
  inexistente, copy() fuera del ámbito de una continuación async (Command Line API solo
  existe en evaluación sincrona de nivel superior), y ASI con un `[` inicial que se
  interpretó como índice de la expresión anterior.

### 8.5 Notebook y cierre de bloques

- Todo sub-bloque de notebook inicia con celda bootstrap autocontenida (rutas, imports,
  carga de artefactos del repo); ningún sub-bloque depende de variables de kernels
  anteriores (los reinicios son parte del protocolo de medición, H15).
- Reporte y notebook se construyen en paralelo al código, no al final.
- Código por bloques pequeños y autocontenidos: propósito, código, verificación. Se cierra
  con evidencia antes de abrir el siguiente bloque.
- No contradecir las decisiones firmadas de la sección 4.
- Al cerrar cada bloque o fase: actualizar sección 3 y bitácora (sección 11), y commit.
- Al emitir handoff: PROYECTO.md regenerado completo y prompt de invocación guardado como
  archivo adjunto a la sesión nueva, junto con los documentos compañeros.

---

## 9. Pendientes abiertos

- [ ] Fecha y hora exactas de la entrega U4.
- [ ] Confirmar a quién corresponde el no. de control 22ISC006.
- [ ] Roles rotativos del equipo para U4 (en U3 lideró Rosa Karina; falta definir U4).
- [ ] Logo institucional para portada del reporte.
- [ ] Copiar a resultados_u4 la captura del requerimiento PRO de Hugging Face (H6).
- [ ] Decidir si Firestore entra en alcance (D6); por defecto NO y se documenta como trabajo
      futuro.
- [ ] Export K4 (evidencia_f4b2_local.json) y capturas K1/K5 a resultados_u4/f4_4_2/.
- [ ] Commit f4b-2: web/index.html + web/app.js + web/styles.css + resultados_u4/f4_4_2 +
      PROYECTO.md reorganizado (marcadores y fix en el mismo commit, D16).
- [ ] Confirmación live f4b-2 tras el deploy: integridad f4b-2 en autodiagnóstico + K1
      (30 s con persona en cuadro) + K2 en la app pública.
- [ ] SHA256 y duración del video vertical re-exportado; video_metadata.txt.
- [ ] Identificar/renombrar las capturas genéricas de 59b3384 y confirmar cobertura de la
      evidencia del build previo con FAIL de 40 px y capturas V1-V4.
- [ ] notebooks/U4A3_proyecto.ipynb paralelo y docs/U4A3.22ISC006.pdf.
- [ ] Guion de exposición y ensayo cronometrado (equipo); plan B sin red para el aula.
- [ ] Mitigaciones H17/H27 (re-anotación, detector externo, aumento con guantes propios):
      fuera de alcance U4; mencionar como trabajo futuro en el reporte.

---

## 10. Roadmap por fase

| Fase | Estado | Commit | Resumen |
|---|---|---|---|
| F2-2.3 | CERRADA 2026-12-10 | 10287e3 | training/train_yolo.ipynb: fine-tuning local D10, 38 épocas, mejor 28; evaluación test en dos protocolos y comparación contra Tabla 4 de U3; export models/yolo_epp.onnx (opset 17, fp32, estático) verificado (H14); models/yolo_config.json como contrato de producción |
| F2-2.4 | CERRADA 2026-12-12 | 1d8f4d1 | api/logic/association.py (12/12 auto-pruebas); etapa persona D11 verificada; pipeline de dos etapas sobre 80 imágenes con veredictos por persona; calibración D12 congelada; auditoría visual y forense documentadas (H17) |
| F3 | CERRADA 2026-12-12 | 672f040 | /predict/frame con paridad 121/121 (D13); /predict/scene (D2); tracker + deque + histéresis con medición 14->1 (D3); pin de hilos y RSS de contenedor (H22, H15); sesiones + SQLite (D6/RF4); redeploy y evidencia remota f3-ses-1. Hallazgos H18-H23 |
| F4 | CERRADA 2026-12-13 | 59b3384 + f4b-2 pendiente | Frontend trío con CU1/CU2/CU3 y autodiagnóstico; cierre de verificación completo (re-smoke V2-V4, V5@375, T1 claro, W5-W6, X2-X6, Y1); H30 con causa raíz y fix f4b-2 local (K1-K6); confirmación live pendiente |
| F5 | CERRADA 2026-12-13 | f64a513 | Datos nuevos propios: 12 fotos + foto de dos personas + video vertical 1080x1440; C1, C2, C4, C5 PASS; C3 FAIL como H27 con barrido forense; H28 mitigado y validado con re-encuadre vertical; H29 firmado; recall "sin EPP" 8/8, cero falsos "cumple" |
| F6 | PENDIENTE | — | Reporte U4A3.22ISC006.pdf contra lista de cotejo criterio por criterio usando U3A3 como plantilla; notebook paralelo; material de apoyo; demo en vivo según D18; exposición y preguntas a cargo del equipo; plan B sin red y plan B de demo |

---

## 11. Bitácora de sesiones

- **2026-12-09 | Qwen + Takis |** F0 cerrada: estructura, .gitignore, venv, requirements
  fijados, check_env confirma TF 2.21.0 y carga de cnn_final.keras (salida (None, 5)).
  Incidente: check_env.py creado fuera del repo por workspace de VS Code en U4 Final;
  corregido abriendo vigia-epp como workspace.
- **2026-12-09 | Qwen + Takis |** D8/D9: GCP descartado por verificación de pago (captura
  guardada); HF Spaces descartado por Docker/Gradio de pago; Render confirmado sin método de
  pago. F1 cerrada: https://vigia-epp.onrender.com live, build 36 s, /health 200 OK desde PC
  y celular, PORT inyectado 10000.
- **2026-12-09 | Qwen + Takis |** D10 firmada: entrenamiento local en RTX 4060 Laptop (torch
  2.14.1+cu126, CUDA True). Bloque 2.1 cerrado: dataset en data/ con conteos 1124/60/20.
  requirements-dev.txt generado.
- **2026-12-09 | Qwen + Takis |** Bloque 2.2, intentos 1 y 2: hallazgo H1 (aumento de datos
  en el grafo de servicio de U3 rompe tf2onnx) y H2 (FailedPreconditionError de TF bajo
  OneDrive). Poda verificada con diferencia 0.00e+00; intermedio mudado al temporal.
- **2026-12-10 | Qwen + Takis |** Bloque 2.2 CERRADO: cnn_scene.onnx de 8.53 MB, entrada
  imagen_entrada (160,160,3), salida output_0 (5), diferencia máxima TF vs ONNX 7.45e-06.
  Verificación numérica OK.
- **2026-12-10 | Qwen + Takis |** Handoff: PROYECTO.md regenerado completo y prompt de
  invocación emitido para continuar en sesión nueva a partir del bloque 2.3.
- **2026-12-10 | Qwen + Takis |** Incidente de kernel diagnosticado con baterías 3-4: H7
  (pet.exe ENOENT, reinstalación limpia verificada). Nota CP850 en pyvenv.cfg.
- **2026-12-10 | Qwen + Takis |** 2.3a CERRADA: pins y conteos 1124/60/20 OK. H8: pyyaml
  6.0.4 instalada y pineada; primer incidente de cwd (terminal en training/).
- **2026-12-10 | Qwen + Takis |** 2.3b CERRADA: H9 y H10 (descarga oficial yolov8n.pt
  v8.4.0); 38/50 épocas, mejor 28, fitness 0.3275, 5.7 min; evidencia curada en resultados_u4.
- **2026-12-10 | Qwen + Takis |** 2.3c CERRADA: H12 y H13; test en dos protocolos y
  comparación contra Tabla 4 de U3 (celda 8); segundo incidente de cwd -> regla nueva en
  sección 8.
- **2026-12-10 | Qwen + Takis |** 2.3d CERRADA: export opset 17 fp32, H14 aceptado con
  criterio preregistrado (coords_rel 1.78e-06, scores_abs 1.40e-06, paridad 3/3);
  yolo_config.json con aceptado=True; requirements-dev.txt reconciliado (pyyaml 6.0.4, onnx
  1.23.2, tf2onnx 1.17.0; onnxslim ausente deliberado).
- **2026-12-12 | Qwen + Takis |** Cierre administrativo de 2.3: celda de aceptación H14 en
  True, notebook guardado con salidas, PROYECTO.md regenerado con H7-H14 y reglas de cwd y
  bootstrap, commit 10287e3 pushed, /health 200. D11-A firmada para 2.4.
- **2026-12-12 | Qwen + Takis |** 2.4a CERRADA con H15 (RSS v1 roto, remedido 22.6 MB):
  recall persona 11/12 y 3/3, latencia 7.4 ms, paridad H14 OK; yolo_person.onnx y
  person_config.json en repo.
- **2026-12-12 | Qwen + Takis |** 2.4b CERRADA: association.py 12/12 auto-pruebas por dos
  vías de invocación. Correcciones de celdas entregadas: desempaque GT en batería 9 y filtro
  People en barrido D12 (KeyError), anotadas sin hallazgo nuevo.
- **2026-12-12 | Qwen + Takis |** 2.4c CERRADA y BLOQUE 2.4 CERRADO (commit 1d8f4d1): H16
  (concordancia v1 inválida int-vs-str; v2 6/14 y 9/14), D12 congelada (Gloves 0.20, Goggles
  0.20, Hardhat 0.35, Safety Vest 0.25; excepciones Gloves/Goggles con desviación RNF2
  documentada), H17 (omisión GT de chaleco heredada por el detector; auditoría cruda 6/10
  bajo umbral, ajustada 10/10 sin errores geométricos).
- **2026-12-12 | Qwen + Takis |** Handoff: PROYECTO.md reformateado (secciones numeradas,
  inventario corregido, bitácora depurada con hashes) y prompt de invocación
  PROMPT_INVOCACION_U4_F3.md emitido para sesión nueva en F3-3.1.
- **2026-12-12 | Qwen + Takis |** F3-3.1 CERRADA (34e5d5d): api/inference/onnx_runner.py con
  postproceso ONNX puro (decode bytes->BGR + letterbox cv2 + postprocess con NMS por clase),
  api/inference/pipeline.py con carga perezosa, api/main.py con endpoint /predict/frame JSON
  base64. Paridad vs resultados_u4/association_v1/veredictos_personas_d12.csv: C1-C4 PASS
  121/121, C5 latencia mediana 68.7 ms. H18 (cv2.imread rota en rutas con acentos, mitigado
  con imdecode) y H19 (diferencia PIL vs cv2 en letterbox, alineado en D13 con batería A/B de
  5 imágenes diagnosticadas que reproduce el CSV 5/5). Contrato HTTP verificado sobre
  PPE-104 con veredicto exacto, 291 ms primera llamada.
- **2026-12-12 | Qwen + Takis |** F3-3.2 CERRADA (306e5dc): api/inference/scene_classifier.py
  (NHWC [1,160,160,3], normalización dentro del grafo H1/H5), endpoint /predict/scene en
  api/main.py. C1 diff TF-ONNX 9.83e-07, C2 orden y rango PASS, C3 latencia mediana 2.0 ms.
  Incidente de pegado cruzado (parche de función sobre el script de prueba) corregido con
  reemplazo total de archivos. Observaciones PPE-12 (H17 heredada también por la CNN) y
  PPE-110 (divergencia escena-persona, limitación U3 9.1.1) registradas.
- **2026-12-12 | Qwen + Takis |** F3-3.3 CERRADA (91d62b6): api/logic/tracker.py (IoU voraz
  =0.3, deque maxlen=5, k=3, max_age=5, alerta por flanco de subida) y test_f3_tracker.py
  C1-C6 PASS. Medición D3: 14 alertas crudas a 1 con histéresis (92.9 %). Incidente de
  expectativa C3 (cuadro 12 vs 11) documentado con traza de ventanas y control limpio;
  código sin cambios.
- **2026-12-12 | Qwen + Takis |** H20 (350d9d0): pin opencv-python-headless==5.1.0
  inexistente en PyPI (404) provocaba build fallido en Render y deploy estancado en F1
  (openapi solo /health, POST 405 por StaticFiles). Evidencia PyPI: versión válida 5.1.0.95
  con wheels abi3 manylinux x86_64. Corregido requirements.txt a ==5.1.0.95.
- **2026-12-12 | Qwen + Takis |** H21 (f3f54dc): 500 remoto en /predict/* con build vivo y
  rutas registradas; batería Dockerfile/.dockerignore/git ls-files confirma modelos ausentes
  de la imagen por COPY selectivo de F1. Fix: COPY models/ models/.
- **2026-12-12 | Qwen + Takis |** F3-3.4 CERRADA (8cc026e, docs 0db2a56): pin de hilos
  ORT/OpenCV a 1 (H22) lleva régimen remoto de 6698 a 1194 ms mediana (5.6x), cumple RNF1 en
  free tier; paridad local 121/121 preservada. H15 cerrado con RSS de contenedor: idle 73.8
  / cargado 204.3 / delta 130.5 MB, headroom 307.7. Build tag f3-perf-1 permite detectar live
  sin ambigüedad. Medición con manejo de fallo (ok/ms por llamada) descarta lecturas
  inválidas de peticiones cortadas por swap de deploy.
- **2026-12-12 | Qwen + Takis |** F3-3.5 CERRADA (e8cc2ea) y F3 CERRADA (docs 672f040):
  api/inference/sessions.py (tracker por session_id, tope 32, idle 600 s, encode_jpeg para
  evidencia), api/store/incidents.py (SQLite portable tempfile + WAL, init/insert/list/get/
  count), /predict/frame con session_id opcional y alerts por flanco, /incidencias y
  /incidencias/{id}/evidencia, /health con active_sessions e incidents_total. Batería
  test_f3_sessions.py C1-C4 PASS con run_id (H23): sostenida 1 alerta f2, compliant 0,
  parpadeo aislado 0, frontera 1 alerta f4; evidencia JPEG 155073 B; stateless preservado.
  Incidente H23 (estado residual entre corridas) documentado con rediseño de C1 y caso de
  frontera que fija el significado de k-de-n. Nota D6: persistencia local vs efímera en
  Render, ids acumulan en local.
- **2026-12-12 | Qwen + Takis |** Evidencia remota F3 (build f3-ses-1, 672f040): /health
  rss_mb=86.0 idle; /predict/frame con session_id 3 cuadros no compliant -> 1 alerta frame 2
  missing [Hardhat]; /incidencias 1 item; evidencia 200 image/jpeg 155073 B; stateless
  PPE-104 veredicto exacto; bbox remoto PPE-110 [3.19,156.09,572.04,636.56] coincide con CSV
  redondeado (paridad también en nube). D6 confirmada empíricamente: la incidencia id=1 de
  la corrida anterior desapareció tras el swap (h0 incidents_total=0). Regla nueva en
  sección 8: no medir durante el swap de deploy.
- **2026-12-12 | Qwen + Takis |** F4-4.1 ESPECIFICADO Y REDACTADO (NO aplicado):
  web/index.html (reemplazar placeholder), web/app.js y web/styles.css (crear) con la
  especificación de la sección 10 de entonces (imagen canónica <=1280 px JPEG q=0.9, código
  de color, pastilla /health, favicon inline, tabs con video/hist deshabilitados) y criterios
  V1-V5 preregistrados. Pulido legítimo al re-emitir: eliminada línea redundante
  ctx.drawImage(view,0,0) en drawBoxes (dibujaba el canvas sobre sí mismo).
- **2026-12-12 | Qwen + Takis |** CHECKPOINT FIN DE F3 / HANDOFF A F4: PROYECTO.md
  regenerado completo; PROMPT_INVOCACION_U4_F4.md emitido. F3 queda cerrada con evidencia
  local y remota; el único criterio de la rúbrica U4 sin responder de forma funcional es el 5.
- **2026-12-12 | Qwen + Takis |** F4-4.1 aplicada y verificada parcialmente (487a518): trío
  web commiteado y live. V1 PASS (consola sin errores, pastilla build f3-ses-1), V2 PASS
  (PPE-104 caja verde, present Gloves/Hardhat/Safety Vest), V3 PASS (PPE-110 caja roja,
  missing Hardhat), V4 PASS (frame 1.94 s primera llamada con carga, 1.26 s régimen), V7
  PASS (sin 404 de favicon). H24 y H25 documentados con evidencia. POST de evidencia por
  PowerShell falló por nombre de archivo: el dataset usa nombres Roboflow con hash, no
  PPE-104.jpg.
- **2026-12-12 | Qwen + Takis |** V6 rediseñado para no pasar vacuamente: la lectura de
  /health posterior a los análisis coincidía con un contenedor reiniciado (RSS ~85 MB, BD
  efímera D6), por lo que el invariante se reformuló sobre deltas con testigo de RSS y
  control positivo con session_id único. Tres corridas independientes: RSS
  191.5->195.7->196.6, 84.6->214.8->215.8 y 79.8->209.2->210.4; las tres con alerts [0,0,1] y
  +1 incidencia/+1 sesión. Delta RSS 129.4 MB reproduce los 130.5 MB de F3-3.4.
- **2026-12-12 | Qwen + Takis |** F4 ampliada a CU1, CU2 y autodiagnóstico; D14 (tema
  naranja/azul con modo oscuro), D15 (etiquetas en español solo en presentación), D17
  (retiro de Tailwind CDN). Incidente H26: index.html nuevo servido con app.js viejo produjo
  TypeError en null y página sin estilos. Corregido con frontend autocontenido y después
  refactorizado al trío con contrato de versión f4b-1 (D16): ?v=, vigía de arranque y
  criterio de integridad. Evidencia exportada desde la app en viewport 400 px (Edge 159, UA
  Android Pixel 10): 14 criterios PASS, integridad f4b-1/f4b-1/cargado, V5 táctiles 44 px
  (antes 40 FAIL), contraste oscuro texto 14.40:1 y veredicto 5.15/3.51. Commits d9bb527 y
  38dfdd6 pushed.
- **2026-12-13 | Qwen + Takis |** F5 captura y medición: 12 fotografías propias fuera del
  dataset (4 completas, 4 sin casco, 2 sin chaleco, 2 sin guantes) más foto de dos personas
  (un adulto con EPP y un menor con chaleco amarillo-verde, consentimiento de la tutora
  documentado) y video propio. Ground truth por observación directa fijado antes de correr
  el modelo (F5-C2). Batería de medición con preprocesamiento canónico y normalización EXIF:
  concordancia casco 9/12, chaleco 10/12, guantes 2/12, veredicto 8/12 (F5-C3 FAIL); latencia
  12/12 ok, primera 2518 ms con carga, régimen mediana 1322 ms max 1508 ms (F5-C4 PASS).
  EXIF descartado como causa (orient=1 en las doce). Forense diagnostico_f5_guantes.py: conf
  0.20 2/12, 0.10 2/12, 0.05 6/12, 0.01 9/12; altos de caja de guante 130.1-346.8 px
  canónicos (escala descartada); descomposición en colapso de confianza, miss total, un caso
  de asociación (img_010 conf 0.3042 no asignado) y un falso positivo contenido (img_011
  conf 0.3003). H27 firmado. Encuadre de seguridad: cero "cumple" falsos, recall de "sin
  EPP" 8/8.
- **2026-12-13 | Qwen + Takis |** F5 video: la fuente horizontal 1280 px degradó la detección
  (persona ~323-337 px en tensor) y los cuadros base se leyeron no compliant (H28);
  re-encuadre vertical 1080x1440 en editor gratuito validó la mitigación (caja de persona
  1122 px en marco 960x1280, ~561 px en tensor). Corrida vertical: 1 alerta id=3 pista 0
  cuadro 3, histórico con evidencia y JSON crudo canónico (F5-C5 PASS); W1-W3 PASS, W4 PASS
  en letra con espíritu abierto. H29 firmado: transiciones con casco en mano fuera de la
  caja de persona, oclusión de chaleco por brazos y desenfoque por cámara en mano producen
  veredictos vacilantes no representativos. D18 firmada: demo en vivo con cámara de laptop
  como gancho y narrativa que trabaja con H27; exposición y guion a cargo del equipo.
- **2026-12-13 | Qwen + Takis |** CHECKPOINT FIN DE F4-F5 / HANDOFF A F6: PROYECTO.md
  regenerado completo (H28-H29, D18, métricas F5 en 6.6, inventario f5_reales, pendientes
  depurados) y PROMPT_INVOCACION_U4_F6.md emitido. Quedan por cerrar: verificación fina de
  F4 (re-smoke V2/V3/V4, V5@375, T1 claro, W5, W6, X2-X6, Y1), commits de forense F5 y
  arquitectura.md, notebook paralelo y reporte F6.
- **2026-12-13 (segunda) | Qwen + Takis |** Cierre de verificación F4 commiteado (59b3384):
  pasos 0 y 1a (repo sincronizado, health f3-ses-1), integridad f4b-1 in-page, re-smoke
  V2/V3/V4, V5@375 y T1 claro con JSON exportado, W5/W6/W6r2, X2-X6 y X3r2, Y1 offline.
  Batería H30 E1-E6 y lectura solo-lectura: causa raíz confirmada (begin paraba el stream
  recién adquirido). Fix f4b-2 con marcadores 6/2/1 sin residuo; K1-K6 local PASS (K1: 108
  cuadros, 139 ms). Incidencia 18 (video, pista 0, cuadro 3, missing Gloves) registrada como
  H27 en dirección segura y narrativa D18, no como acierto de ground truth; bbox de persona
  ~1082 px en marco 1280 (~541 px en tensor), encuadre dentro de H28 mitigado. Evidencia en
  resultados_u4/f4_4_2/ (export K4 y capturas pendientes de guardar).
- **2026-12-13 (tercera) | Qwen + Takis |** Reorganización estructural de PROYECTO.md:
  secciones numeradas 1-11, tabla de fases reparada (fila F4-4.2 tenía el estado en la
  columna de contenido), estados al día hasta 59b3384, inventario 6.1 corregido
  (arquitectura.md commiteada en f64a513; f4_4_2 separado), línea de instrucciones pegada
  como contenido en 6.6 sustituida por la entrada de métricas del fix f4b-2, pendientes
  depurados y roadmap compactado. Sin datos nuevos ni hallazgos borrados.