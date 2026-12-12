# PROYECTO.md — VigIA EPP (Unidad 4)

Actualizado: 2026-12-12 · Estado: U4 EN CURSO · Fase actual: F3 · Bloque actual: F3-3.1 (por abrir)
Commits de referencia: 10287e3 (cierre 2.3) · 1d8f4d1 (cierre 2.4, HEAD origin/main)
Entrega final U4: semana del 14 de diciembre de 2026 [PENDIENTE: fecha y hora exactas]

SESION NUEVA / OTRA IA: lee este archivo COMPLETO antes de proponer o tocar nada.
No recetes fases cerradas. No inventes cifras, metricas, rutas ni resultados:
todo dato ausente se marca [PENDIENTE]. Documentos companeros obligatorios
(pidelos si no estan adjuntos): VigIA_EPP_Documento_Maestro.md,
Guia_Proyecto_Asignatura_VCyML.pdf, Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx,
U1A3.22ISC006.pdf, U2A3.22ISC006.pdf, U3A3.22ISC006.pdf.

## 1. Objetivo y origen

- Proyecto de asignatura: Vision por Computadora y Machine Learning (INM-2508).
- Institucion: Instituto Tecnologico Superior de Ebano, S.L.P.
- Programa: Ingenieria en Sistemas Computacionales, 9. semestre. Aula B-12.
- Docente: M.T.I. Jose Refugio Ruiz Garcia.
- Proyecto: VigIA EPP — verificacion de Equipo de Proteccion Personal en obras de
  construccion mediante vision por computadora. Analiza imagenes de camaras ya
  instaladas y alerta cuando una persona no porta casco, chaleco reflejante o guantes.
- Principio rector: apoya al personal de seguridad, no lo reemplaza. Sin biometria.
- Integrantes: Eliud Aram Gamez Ramos (operador principal de sesiones: Takis),
  Rosa Karina Orduna Puga, Lehidy Itzarely Ibarra Reyes.
- No. de control para nombres de archivo: 22ISC006 [PENDIENTE: confirmar de quien].
- Formato de entrega: UXA3.NoControl.pdf (sin espacios). Valor: 40% de la unidad,
  minimo aprobatorio 28/40.

## 2. Entorno

- SO: Windows 11. Editor: VS Code con el workspace ABIERTO EN vigia-epp
  (NUNCA en la carpeta externa U4 Final: esa confusion ya costo un incidente en F0).
- Raiz del repo (ruta absoluta, con espacios y bajo OneDrive):
  C:\Users\marad\OneDrive\Desktop\9no Semestre\Machine Leearning - Cuco\Prácticas\U4 Final\vigia-epp
- PowerShell 5.1: NO soporta &&. Usar ; o lineas separadas. Rutas con espacios
  SIEMPRE entre comillas.
- venv: .venv (Python 3.13.4). Activar: .venv\Scripts\Activate.ps1 (prompt (.venv)).
- TensorFlow 2.21 CPU. En Windows nativo TF >= 2.11 NO usa GPU: el aviso
  "TensorFlow GPU support is not available on native Windows" es esperado, no un error.
- GPU local: NVIDIA GeForce RTX 4060 Laptop (8 GB VRAM) + Intel Core i7-13620H.
  torch 2.14.1+cu126, CUDA True. Entrenar conectado a la corriente.
- Produccion: onnxruntime 1.20.1, fastapi 0.115.6, uvicorn 0.34.0, pillow 11.1.0,
  numpy 2.1.3. El contenedor NO lleva TensorFlow (D5 extendida).
- Entorno de entrenamiento fijado en requirements-dev.txt (torch, torchvision,
  ultralytics 8.4.231, ipykernel, tf2onnx, onnx, opencv, pyyaml).
- Notebooks: Jupyter dentro de VS Code. Colab queda solo como plan B (D10).
- Nube: Render Web Service plan free, SIN metodo de pago (verificado en Billing).
  0.1 CPU / 512 MB RAM. Duerme tras ~15 min sin trafico: despertar con una peticion
  HTTP antes de capturas o pruebas. Health check de plataforma: GET /health cada 5 s.
  Render inyecta PORT (observado: 10000); api/config.py lo respeta.
- Repo: https://github.com/HdNAEliud/vigia-epp, rama main. Build de Render desde GitHub.
- Dataset: Roboflow Universe "PPE Detection" (CC BY 4.0), formato YOLOv8, 5 clases en
  orden: Gloves, Goggles, Hardhat, People, Safety Vest. Splits 1124/60/20 copiados en
  data/ (ignorada por Git). Conteos verificados el 2026-12-09.

## 3. Estado de fases

| Fase | Contenido | Estado |
| --- | --- | --- |
| U1 | Planeacion, requisitos, dataset, TDA, roles | CERRADA (entregada 2026-09-10) |
| U2 | Baseline MLP + comparacion de nube | CERRADA (entregada 2026-10-15) |
| U3 | CNN MobileNetV2 + fine-tuning + comparacion | CERRADA (entregada 2026-11-12) |
| F0 | PROYECTO.md, estructura, entorno, check_env | CERRADA 2026-12-09 |
| F1 | API minima + Docker + deploy Render | CERRADA 2026-12-09 |
| F2-2.1 | Dataset en data/ con conteos verificados | CERRADA 2026-12-09 |
| F2-2.2 | CNN de U3 a ONNX podada y verificada | CERRADA 2026-12-10 |
| F2-2.3 | Notebook de entrenamiento YOLOv8n local | CERRADA 2026-12-10 (10287e3) |
| F2-2.4 | Logica de asociacion EPP-persona con pruebas | CERRADA 2026-12-12 (1d8f4d1) |
| F3-3.1|Endpoint /predict/frame, postproceso ONNX puro, paridad 121/121 vs 2.4c|CERRADA 2026-12-12 (34e5d5d)|
| F3-3.2|Endpoint /predict/scene con cnn_scene.onnx (D2), paridad TF-ONNX 9.83e-07|CERRADA 2026-12-12 (306e5dc)|
| F3-3.3|Tracker IoU + deque + histeresis k-de-n (D3), medicion 14 a 1 alertas|CERRADA 2026-12-12 (HASH-A)|
| F3-3.4|Pin de hilos ORT/OpenCV a 1 bajo cuota CFS; RSS de contenedor medido|CERRADA 2026-12-12 (8cc026e)|
| F3|Tracker IoU, deque + histeresis k-de-n, SQLite, RSS en Render, redeploy|EN CURSO (siguiente: F3-3.3)|
| F4 | Frontend web (foto, video en vivo, historico) | PENDIENTE |
| F5 | Pruebas con datos y video reales + metricas | PENDIENTE |
| F6 | Reporte U4 + material + ensayo de demo | PENDIENTE |

Regla de oro conservada: se despliega antes de tener el modelo definitivo.
F1 ya aseguro el criterio 3 de la rubrica con el esqueleto en linea.

## 4. Decisiones tecnicas firmadas

### 4.1 Heredadas de U1-U3 (NO se rediscuten)

- Recall prioritario sobre precision para "sin EPP" (Doc. Maestro 3.3).
- RF2: detectar por separado casco, chaleco y guantes. No etiqueta unica.
- Plataforma web responsiva primero. Sin app movil nativa.
- Formulacion multi-etiqueta: salida sigmoide, binary_crossentropy.
- Sin identificacion biometrica (RNF4).

### 4.2 Unidad 4

- D1 — Modelo final de dos etapas: YOLOv8n fine-tuneado sobre las anotaciones YOLO
  del dataset (imgsz=640) + asociacion geometrica EPP->persona. Justificacion:
  Tabla 1 de U3: mediana de alto de guante 28.25 px a 160 px vs 113.00 px a 640 px.
  La deteccion a resolucion nativa resuelve por diseno el problema de resolucion.
- D2 — La CNN de U3 NO se descarta: queda como clasificador de escena (/predict/scene)
  y respaldo cuando no hay personas detectadas. Continuidad U1-U4 que premia la rubrica.
- D3 — RNN: NO se integra LSTM/GRU en la arquitectura. Memoria temporal explicita en el
  backend: tracker por IoU + buffer circular (deque, TDA justificado en U1) + histeresis
  k-de-n cuadros. Tres argumentos: (a) no existen secuencias etiquetadas, una GRU no
  tendria senal de supervision; (b) el parpadeo de un cuadro se resuelve a nivel de
  aplicacion; (c) es auditable ante NOM-017-STPS-2001 ("3 de 5 cuadros" se explica,
  una caja negra no). Se MEDIRA la reduccion de alertas por parpadeo con y sin
  histeresis: la ficha U4 evalua la justificacion, no la presencia de la capa.
- D4 — Un solo contenedor: FastAPI + Uvicorn sirve API REST y frontend estatico en el
  mismo origen (sin CORS, una URL). Frontend HTML + JS vanilla + Tailwind por CDN.
  Camara en vivo con getUserMedia + canvas.
- D5 — YOLO en produccion con ONNX Runtime, no torch. Extension firmada en F2: la CNN de
  U3 tambien viaja en ONNX (cnn_scene.onnx); el contenedor no incluye TensorFlow.
- D6 — Incidencias (RF4) en SQLite dentro del contenedor. Limitacion documentada: el FS
  de Render es efimero entre reinicios. Firestore como opcional si el tiempo alcanza.
  No afirmar persistencia real sin haberla implementado.
- D7 — Reformulada: no hay min-instances que subir. El servicio free duerme tras ~15 min;
  regla operativa: despertarlo con una peticion antes de capturas, pruebas o demo.
- D8 — Historica: Hugging Face Spaces evaluado y descartado el 2026-12-09: su nivel
  gratuito ya no ejecuta Docker ni Gradio (solo Static). Evidencia pendiente de copiar
  a resultados_u4 (ver pendientes).
- D9 — Plataforma final: Render Web Service free sin metodo de pago. Build desde GitHub,
  runtime Docker, puerto por variable PORT. Plan B si hubiera exigido tarjeta:
  PythonAnywhere free con adaptador WSGI (a2wsgi). No fue necesario.
- D10 — Entrenamiento oficial de YOLOv8n: LOCAL en la RTX 4060 Laptop mediante Jupyter en
  VS Code. Colab queda como plan B documentado y como ruta de reproduccion para
  integrantes sin GPU. El notebook detecta el dispositivo automaticamente.
- D11 — Localizador de personas (firmada 2026-12-12, motivada por H13): segunda etapa con
  YOLOv8n COCO original exportado a ONNX estatico imgsz 320 (models/yolo_person.onnx),
  filtrado a clase 0, conf 0.25, corre siempre. Evidencia 2.4a: recall de cobertura 11/12
  valid y 3/3 test, latencia mediana 7.4 ms CPU, paridad H14 coords_rel 3.91e-06,
  scores_abs 3.41e-06, funcional 3/3, delta RSS 22.6 MB remedido (H15).
- D12 — Calibracion de umbrales por clase adelantada de F3 a 2.4c (firmada 2026-12-12):
  seleccion SOLO sobre valid, max F1 objeto-level (IoU 0.5) sujeto a precision >= 0.85
  (RNF2); empate mayor recall, luego menor conf. Resultado congelado: Gloves 0.20,
  Goggles 0.20, Hardhat 0.35, Safety Vest 0.25; iou_nms 0.45; conf_persona 0.25.
  Excepciones sin piso: Gloves y Goggles. Desviacion RNF2 documentada para guantes:
  precision plana 0.714-0.769 en toda la rejilla, meta >85% inalcanzable con este
  detector en cualquier umbral. Test evaluado una sola vez con umbrales congelados.
  D13 — Alineacion del preprocesamiento de produccion con cv2 (firmada 2026-12-12):
  el letterbox de OnnxDetector usa cv2.resize INTER_LINEAR + cv2.copyMakeBorder
  (BORDER_CONSTANT, 114) en lugar de PIL BILINEAR + np.pad. Motivacion: la
  referencia 2.4c se computo con ultralytics (que usa cv2); con PIL, cinco imagenes
  diagnosticadas presentaban personas marginales (volteos de confianza 0.05-0.10
  alrededor de conf_persona=0.25) en ambas direcciones, causando 13 discrepancias
  de conteo. Con cv2, 5/5 casos reproducen el CSV exacto sin mover ningun umbral
  congelado en D12. opencv-python-headless==5.1.0 pineado en requirements.txt.

## 5. Hallazgos documentados (material del reporte U4)

- H1 — El SavedModel de U3 incluyo el bloque de aumento de datos (aumento_datos:
  RandomFlip, RandomRotation, RandomZoom, RandomContrast, RandomBrightness) dentro del
  grafo de servicio. En inferencia esas capas son identidad (verificado: diferencia
  0.00e+00 original vs podado), pero tf2onnx no tiene equivalente ONNX para
  StatelessRandomUniformV2 ni ImageProjectiveTransformV3 y el primer ONNX convertido
  resulto INVALID_GRAPH. Correccion: poda del bloque, re-export del SavedModel de solo
  inferencia y reconversion. Verificacion final: diferencia maxima TF vs ONNX 7.45e-06.
  cnn_scene.onnx pesa 8.53 MB contra 20.80 MB del .keras.
- H2 — TensorFlow 2.21 en Windows falla con FailedPreconditionError ("models is not a
  directory") al crear directorios anidados con ruta relativa bajo OneDrive. Regla:
  artefactos intermedios al temporal del SO con ruta absoluta; solo el ONNX final vive
  en el repo.
- H3 — Render inyecta PORT=10000; api/config.py lo lee con default 7860 solo para local.
- H4 — El aviso de pip sobre sse-starlette fue sintoma de instalar fuera del venv
  (Python global). Diagnosticado y corregido activando .venv antes de instalar.
- H5 — Capas del modelo U3, en orden: imagen_entrada, aumento_datos, normalizacion,
  mobilenetv2_1.00_160, gap, dropout_cabeza, presencia_epp. Entradas/salidas ONNX:
  imagen_entrada -> output_0.
- H6 — Evaluacion de nube con evidencia: GCP descartado por verificacion de pago en el
  alta (captura guardada); HF Spaces descartado por Docker/Gradio de pago (captura en
  chat, pendiente de guardar); Render confirmado sin metodo de pago. La narrativa de
  costo cero del proyecto queda sostenida con evidencia en los tres frentes.
- H7 — Kernel picker de VS Code vacio y aviso de interprete invalido: causa raiz ENOENT
  de pet.exe (python-env-tools de ms-python.python 2026.10.0); el bin solo contenia
  ThirdPartyNotices.txt (instalacion incompleta, sin evidencia de cuarentena: unica
  deteccion de Defender del 27-nov sobre un zip ajeno al proyecto). Corregido con
  reinstalacion limpia verificada (Test-Path de pet.exe True). Nota: la linea command
  de pyvenv.cfg muestra mojibake "PrÃ¡cticas" por consola CP850 leyendo UTF-8;
  cosmetico, sin efecto funcional.
- H8 — pyyaml es dependencia transitiva de ultralytics y no estaba pineada en
  requirements-dev.txt: ModuleNotFoundError 'yaml' con kernel correcto. Instalada 6.0.4
  y pineada; reconciliados onnx 1.23.2 y tf2onnx 1.17.0 (usados en 2.2/2.3d). onnxslim
  ausente deliberado: export con simplify=False para no instalar dependencias sin pin.
- H9 — ultralytics 8.4.231 no autodescarga stems locales: load_checkpoint solo descarga
  prefijos remotos; un nombre local ausente llega como FileNotFoundError hasta
  torch.load. Descarga explicita con attempt_download_asset (descargador oficial de la
  libreria).
- H10 — El nombre canonico del activo COCO es yolov8n.pt; yolo8n.pt no existe en
  GITHUB_ASSETS_NAMES ni en los activos del release v8.4.0, y attempt_download_asset
  devuelve la ruta sin descargar para nombres desconocidos (fallo silencioso). El
  nombre incorrecto se introdujo en la CONFIG de 2.3a y se corrigio con evidencia de la
  lista de activos de la version instalada.
- H11 — Desbalance de clases medido: Goggles 1 instancia en valid y 0 en test (no
  evaluable); People debil en valid (P 0.289) frente a Safety Vest (P 0.878). Propiedad
  del dataset, no fallo de entrenamiento; condiciona lectura de metricas y diseno de 2.4.
- H12 — API de Metric en ultralytics: box.map50 y box.map son escalares (medias); los
  arreglos por clase paralelos a ap_class_index son box.ap50 y box.ap (los que usa la
  tabla por clase del propio validador). Indexarlos como arreglos produce IndexError.
- H13 — People NO operativa en test: mAP50 0.008, mAP50-95 0.005; protocolo fijo TP 0/3
  con 1 FP. La asociacion geometrica EPP->persona de D1 no puede depender de la clase
  People del fine-tune. Resuelto con D11 (localizador COCO de segunda etapa).
- H14 — Diferencia torch vs ORT de yolo_epp.onnx: absoluta global 1.02e-03, mayor que el
  7.45e-06 de 2.2 porque la salida mezcla coordenadas en px (0-640) con confianzas
  (0-1). Descomposicion: coords_rel max 1.78e-06, scores_abs max 1.40e-06, paridad
  funcional 3/3. Desactivar optimizaciones de ORT NO reduce la diferencia (mismo orden,
  direcciones mixtas): la causa es orden de acumulacion float32 de kernels CPU (oneDNN
  torch vs MLAS ORT) con variabilidad entre corridas; la prediccion de reduccion no se
  cumplio y se documenta. Aceptado bajo criterio preregistrado: scores_abs<=1e-4,
  coords_rel<=1e-5, paridad True.
- H15 — La medicion de RSS de 2.4a v1 reporto 0.0 MB: llamada Win32 GetProcessMemoryInfo
  sin prototipos ctypes (pseudo-handle truncado a 32 bits) y BOOL de retorno no
  chequeado; el criterio delta<=250 MB pasaba vacuamente. Corregido con prototipos
  explicitos y remedido en kernel fresco: base 1081.9 MB, con 3 sesiones 1104.5 MB,
  delta 22.6 MB (coherente con la suma en disco de los artefactos añadidos, 21.69 MB).
  Los absolutos son cota superior del kernel de desarrollo (incluye torch/CUDA); el RSS
  del contenedor en Render se mide en F3.
- H16 — La concordancia GT v1 de 2.4c era invalida: el lado GT comparaba indice int contra
  nombre str (ec == r), siempre falso, y gt_missing salia siempre las tres clases (2/14).
  Corregida en v2 con mapeo indice->nombre: 6/14 pre-calibracion y 9/14 con D12. Causas
  residuales declaradas: detector_miss (recuperado por D12), gt_parcial (cajas GT people
  que excluyen EPP anotado, PPE-254 y PPE-672) y detector_fp no distinguible de omision
  GT con este etiquetado.
- H17 — Omision de anotacion de Safety Vest en un subconjunto de imagenes: personas con
  chaleco naranja o amarillo-verde evidente sin fila GT de chaleco (PPE-12, PPE-170,
  PPE-202; sub-caso de ontologia: chaqueta gris con bandas reflejantes en PPE-441). El
  detector fine-tuneado hereda la omision: no produce caja de chaleco ni a conf 0.10
  (forense 2.4c-10). Los veredictos coinciden con el GT y difieren de la realidad visual;
  ningun umbral lo corrige porque no hay deteccion que recuperar. Auditoria visual del
  operador (2026-12-12): concordancia cruda 6/10 imagenes (9/13 personas), bajo el umbral
  preregistrado 0.80; ajustada excluyendo casos verificados como omision GT: 10/10 sin
  errores geometricos. El instrumento de auditoria queda documentado como contaminado por
  calidad de GT para etiquetas ausentes; ambos numeros van al reporte. Mitigacion
  (re-anotacion o detector externo) fuera de alcance U4. Regla operativa de demo: elegir
  imagenes/video donde GT y vision coincidan, o presentar H17 como limitacion conocida.
  Las 3 alucinaciones de casco en personas GT no portadoras no son distinguibles de la
  misma omision de GT con este etiquetado; se reportan como no distinguibles.
  - H18 — cv2.imread en Windows con rutas que contienen caracteres no ASCII (la "a"
  acentuada de "Prácticas" bajo OneDrive) llega al decoder ANSI truncada
  ("Pr├ícticas" en el aviso de OpenCV) y devuelve None. No es reproducible en Linux
  (Render). Mitigacion permanente: lectura por bytes + cv2.imdecode; nunca se usa
  cv2.imread con ruta. Aplicada en diagnostico_resize.py y en
  api/inference/onnx_runner.py::decode_bytes_to_bgr.
  - H19 — Paridad funcional del postproceso ONNX puro limitada por el interpolador de
  redimensionado: PIL BILINEAR vs cv2 INTER_LINEAR generan diferencias sub-pixel en
  el tensor de entrada que se propagan a las confianzas finales en ±0.05-0.10. Con
  PIL se observan falsos positivos y negativos marginales (personas con confianza
  entre 0.25 y 0.35) en direcciones opuestas. La referencia 2.4c se computo con
  ultralytics (cv2), por lo que el pipeline de produccion usa cv2 (D13) para
  reproducirla fielmente sin tocar los umbrales congelados D12.
  - H20 — El pin de produccion de OpenCV se escribio con cv2.__version__ (5.1.0, tres
  componentes) en lugar de la version de distribucion de cuatro componentes.
  opencv-python-headless==5.1.0 no existe en PyPI (404); la version valida es
  5.1.0.95 con wheels cp37-abi3 manylinux x86_64 (compatibles cp313). Con el pin
  invalido el build de Render fallo y el servicio conservo el deploy anterior
  (esqueleto F1): openapi.json solo listaba /health y los POST a /predict/*
  respondian 405 desde el montaje StaticFiles. Fallo silencioso desde fuera porque
  /health sigue 200 (VERSION_API constante). Corregido a ==5.1.0.95; leccion:
  pinear por version de distribucion (pip show), no por cv2.__version__.
   - H21 — El Dockerfile de F1 hacia COPY selectivo de api/ y web/ (escrito cuando no
  existian modelos en el repo). Al integrar F3, /predict/frame y /predict/scene
  respondian 500 en Render y 200 en local: la decodificacion cv2 pasaba y la carga
  de sesiones ONNX fallaba por archivo inexistente. Los modelos si estaban en Git
  (git ls-files models) y .dockerignore no excluia los .onnx; faltaba COPY models/.
  Corregido agregando la linea; leccion: copiar al contenedor el inventario de
  artefactos que el codigo lee en runtime, no el esqueleto inicial.
   - H22 — En Render free (0.1 CPU, cuota CFS) los pools de hilos por defecto de ONNX
  Runtime y OpenCV se sobre-suscriben y se throttlean en rafagas: /predict/frame en
  regimen mediana 6698 ms, fuera de RNF1 (video <=2-3 s). Fix sin tocar modelos ni
  umbrales: intra_op_num_threads=1, inter_op_num_threads=1,
  session.intra_op.allow_spinning=0 y cv2.setNumThreads(1). Regimen pasa a mediana
  1194 ms (rango 1098-1200), 5.6x mas rapido, cumple RNF1. Paridad local preservada
  121/121. Tradeoff: en local de 16 hilos un hilo es mas lento (112.0 vs 68.7 ms
  mediana), aceptable. Leccion: bajo cuota CFS estrecha, un hilo por sesion rinde
  mas que muchos hilos throttled.

## 6. Inventario de artefactos

### 6.1 En el repo (Git)

- API y despliegue: api/config.py, api/main.py (/health + montaje de estaticos),
  api/inference|logic|store (paquetes; logic ya contiene association.py),
  web/index.html (placeholder), Dockerfile, .dockerignore, requirements.txt
  (produccion, sin TensorFlow), requirements-dev.txt (entrenamiento, reconciliado con
  pyyaml/onnx/tf2onnx pineados), check_env.py, check_onnx.py, export_cnn_onnx.py,
  PROYECTO.md, .gitkeep en docs/notebooks/training.
  api/inference/onnx_runner.py (postproceso ONNX puro con cv2),
  api/inference/pipeline.py (dos etapas + asociacion),
  test_f3_parity.py (prueba de paridad con criterios C1-C5),
  diagnostico_resize.py y diagnostico_personas.py (baterias forenses usadas en F3-3.1).
  api/inference/scene_classifier.py y test_f3_scene_parity.py
- Modelos y contratos: models/config_despliegue.json, models/cnn_scene.onnx
  (8,944,633 B, verificado), models/yolo_epp.onnx (12,750,257 B, verificado H14),
  models/yolo_config.json (contrato de produccion, aceptado=True, umbrales D12),
  models/yolo_person.onnx (12,698,162 B), models/person_config.json.
- Logica: api/logic/association.py (funciones puras stdlib, 12/12 auto-pruebas).
  api/logic/tracker.py, test_f3_tracker.py
- Notebooks: training/train_yolo.ipynb (con salidas), training/person_stage.ipynb
  (con salidas).
- Evidencias: resultados_u4/evidencia_alta_gcp_requerimiento_pago.png,
  resultados_u4/yolo_train_v1/ (args.yaml, results.csv, results.png),
  resultados_u4/yolo_test_v1/ (per_class_test_conf05.csv, metrics_test.json,
  confusion_matrix.png, BoxPR_curve.png), resultados_u4/person_stage_v1/metrics.json,
  resultados_u4/association_v1/ (veredictos_personas.csv, veredictos_personas_d12.csv,
  resumen.json, resumen_d12.json, concordancia_gt.json, concordancia_gt_d12.json,
  calibracion_valid.json, descomposicion_veredictos.json, auditoria/ 10 overlays
  pre-D12, auditoria_d12/ 10 overlays D12, diagnostico/ 4 overlays).

### 6.2 Fuera de Git (pesados o ignorados)

- models/cnn_final.keras (21,813,905 B), data/train|valid|test + data.yaml (1124/60/20)
  y sus labels.cache generados por ultralytics, models/saved_model_final/ (U3, origen de
  la conversion ONNX).
- Corridas y pesos de YOLO (best.pt, last.pt, runs completos) en
  C:\Users\marad\AppData\Local\Temp\vigia_yolo (H2).

### 6.3 Por generar

- Endpoints tracker por IoU, deque + histeresis k-de-n,
  SQLite de incidencias (F3); web/app.js, web/styles.css y favicon (F4);
  docs/arquitectura.md (F1-F6); notebooks/U4A3_proyecto.ipynb (paralelo);
  resultados_u4/* (evidencias restantes de F5); docs/U4A3.22ISC006.pdf (reporte final).

### 6.4 Nota de unidades

Los logs de ultralytics/TF reportan MiB etiquetados como MB; el inventario usa bytes
(cnn_scene 8,944,633 B = 8.53 MiB; yolo_epp 12,750,257 B = 12.16 MiB;
yolo_person 12,698,162 B = 12.11 MiB).

### 6.5 Metricas de referencia U3 (test, 20 imagenes, umbral 0.5)

Gloves P 1.0000 R 0.8333 F1 0.9091 (soporte 6) | Goggles F1 0.0000 (soporte 0, no
evaluable) | Hardhat P 0.7333 R 0.8462 F1 0.7857 (13) | People F1 0.0000 (2) |
Safety Vest P 0.8889 R 0.8000 F1 0.8421 (10). Micro: P 0.8276 R 0.7742 F1 0.8000.
Validacion post fine-tuning: val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018.
Latencia CPU lote=1: 92.8 ms; extremo a extremo 97.1 ms.

### 6.6 Metricas U4 acumuladas

- Build Render clone-a-live: 36 s (2026-12-09). pip install en build: 13 s.
- Diferencia TF vs ONNX (cnn_scene): 7.45e-06. Poda de aumento: 0.00e+00.
- Entrenamiento YOLOv8n: 38/50 epocas, early stopping patience 10, mejor epoca 28,
  fitness 0.3275, 5.7 min medidos, batch 16, imgsz 640, semilla 42, SGD lr0 0.01.
- Validacion best.pt: P 0.5111 R 0.6283 mAP50 0.5414 mAP50-95 0.3046.
- Test ultralytics (maximo F1 por clase): P 0.9337 R 0.5659 mAP50 0.6663 mAP50-95 0.3954.
- Test protocolo fijo (conf 0.5, IoU 0.5, nivel objeto): micro P 0.7250 R 0.6591
  F1 0.6905 (TP 29, FP 11, FN 15); macro F1 4 clases evaluables 0.5653; macro 5 clases
  (Goggles=0, convencion U3) 0.4522 vs 0.5074 de U3. Por clase: Gloves 1.000/0.900/0.947
  (10); Hardhat 0.579/0.733/0.647 (15); People 0.000/0.000/0.000 (3); Safety Vest
  0.818/0.562/0.667 (16); Goggles n/a (0). Comparacion completa en celda 8 del notebook.
- Verificacion ONNX YOLO: aceptado bajo criterio H14 (ver seccion 5).
- Etapa persona (2.4a): recall cobertura 11/12 valid, 3/3 test; latencia 7.4 ms (320) y
  28.2 ms (640); delta RSS 22.6 MB.
- Asociacion (2.4c): 121 personas en 71/80 imagenes; cumplidas 4 con D12 vs composicion
  GT con techo 1/15; descomposicion GT-matchable con D12: chaleco miss 0 y guantes miss 0
  (antes 3 y 1); concordancia GT 9/14 con D12 (6/14 pre-calibracion); auditoria cruda
  6/10, ajustada 10/10 (H17).
  F3-3.1: paridad 121/121 (C1 PASS 121 personas, C2 PASS IoU>=0.99, C3 PASS
  veredicto exacto 121/121, C4 PASS 19 EPP no asignadas), latencia local primera
  llamada 291 ms (carga de sesiones incluida), mediana en proceso 68.7 ms. cv2 5.1.0
  headless pineado.
- F3-3.1: paridad 121/121 (C1 conteo, C2 IoU>=0.99, C3 veredicto exacto, C4 19 no
  asignadas); latencia mediana en proceso 68.7 ms; humo HTTP PPE-104 con veredicto
  exacto, 291 ms primera llamada. cv2 5.1.0 headless pineado (D13).
  F3-3.2: paridad TF vs ONNX mismo tensor 9.83e-07 (C1), cinco probabilidades en
  [0,1] (C2), latencia mediana ORT 2.0 ms (C3). Observaciones: PPE-12 reproduce la
  omision H17 en la CNN de escena (Safety Vest 0.0198); PPE-110 diverge escena vs
  persona (limitacion 9.1.1 de U3), justifica D1 primaria y D2 respaldo.
  F3-3.3 (D3): secuencia sintetica de 40 cuadros con parpadeo y bloque sostenido:
  alertas crudas 14, con histeresis k=3/n=5 una sola (reduccion 92.9%). Una pista
  en 40 cuadros; confirmacion en cuadro 11 en secuencia mixta (el parpadeo del
  cuadro 7 sigue en la ventana 7..11) y en cuadro 12 con ventana limpia (latencia
  k=3); expiracion de pista tras 6 cuadros vacios (max_age=5); modulo solo stdlib.
  Incidente de expectativa: C3 v1 preregistrada en cuadro 12 omitio el parpadeo 7
  dentro de la ventana; corregida con derivacion explicita y control de ventana
  limpia, sin tocar el codigo.
- F3-3.4 (H22, cierre H15): regimen remoto /predict/frame multi-hilo 6698 ms ->
  un hilo mediana 1194 ms (1098-1200), 5.6x; primera llamada con carga 1997 ms.
  RSS contenedor Render: idle 73.8 MB, cargado 204.3 MB, delta 130.5 MB, headroom
  307.7 MB sobre 512. H15 queda cerrado con numero de contenedor (sustituye la cota
  superior del kernel local). Paridad local post-pin 121/121; mediana local post-pin
  112.0 ms.

## 7. Rubrica U4 (40 pts, minimo 28) y fase que la responde

| # | Criterio | Pts | Fase |
| --- | --- | --- | --- |
| 1 | Entrega puntual del proyecto completo | 2 | F6 |
| 2 | Modelo final integrado (+ RNN si aplica) | 4 | F2, F3 |
| 3 | Modelo/API desplegado en la nube | 5 | F1 (cerrado) |
| 4 | Arquitectura de despliegue documentada | 3 | F1, F6 |
| 5 | Aplicacion web/movil funcional | 5 | F4 |
| 6 | Probado con datos reales o nuevos | 3 | F5 |
| 7 | Material de apoyo preparado | 3 | F6 |
| 8 | Demostracion en vivo del sistema | 4 | F6 |
| 9 | Expone con claridad el proyecto | 3 | F6 |
| 10 | Responde con dominio a preguntas | 3 | F6 |
| 11 | Trabajo en equipo consistente | 5 | transversal |

## 8. Reglas del agente

- Tono academico objetivo. CERO emojis en reportes, documentacion y codigo.
  Emojis permitidos solo en la conversacion de chat.
- Espanol tecnico latinoamericano, sin relleno.
- No inventar cifras: toda metrica sale de una ejecucion real o se marca [PENDIENTE].
- No contradecir las decisiones firmadas de la seccion 4.
- Codigo por bloques pequenos y autocontenidos: proposito, codigo, verificacion.
  Se cierra con evidencia antes de abrir el siguiente bloque.
- Reporte y notebook se construyen en paralelo al codigo, no al final.
- PowerShell: ; no &&. Rutas con espacios entre comillas.
- Verificar cwd con Get-Location antes de comandos con rutas relativas (cuatro
  incidentes: instalacion de pyyaml y tres listados de evidencia). El terminal integrado
  puede abrir en training/ y no en la raiz del repo; activar el venv no cambia el cwd.
- Todo sub-bloque de notebook inicia con celda bootstrap autocontenida (rutas, imports,
  carga de artefactos del repo); ningun sub-bloque depende de variables de kernels
  anteriores (los reinicios son parte del protocolo de medicion, H15).
- Artefactos intermedios al temporal del SO, nunca al repo (H2).
- Ante un error raro: bateria de reconocimiento (comandos de diagnostico) antes de
  acumular fixes a ciegas.
- Solo herramientas gratuitas o nivel gratuito. Nada de pago.
- Al cerrar cada bloque o fase: actualizar seccion 3 y bitacora (seccion 11), y commit.
- Al emitir handoff: PROYECTO.md regenerado completo y prompt de invocacion guardado
  como archivo adjunto a la sesion nueva, junto con los documentos companeros.

## 9. Pendientes abiertos

- [ ] Fecha y hora exactas de la entrega U4
- [ ] Confirmar a quien corresponde el no. de control 22ISC006
- [ ] Copiar a resultados_u4 la captura del requerimiento PRO de Hugging Face (H6)
- [ ] Roles rotativos del equipo para U4 (en U3 lidero Rosa Karina; falta definir U4)
- [ ] Logo institucional para portada del reporte
- [ ] Fuente y licencia de video real de obra para F5
- [ ] favicon para el frontend (404 observado en logs de Render desde F1)
- [ ] Decidir si Firestore entra en alcance (D6)
- [ ] Mitigacion H17 (re-anotacion o detector externo de chaleco): fuera de alcance U4;
      decidir si se menciona como trabajo futuro en el reporte
- [ ] Seleccion de imagenes/video para demo y F5 evitando casos H17, o diapositiva de
      limitacion conocida
- [ ] Agregar "copiador de rutas (ignorar).md" a .gitignore o commitearlo (archivo
      personal del operador, modificado sin seguimiento)

## 10. Roadmap detallado

- F2-2.3 (CERRADA 2026-12-10, 10287e3) — training/train_yolo.ipynb: fine-tuning local
  D10, 38 epocas, mejor 28; evaluacion test en dos protocolos y comparacion contra
  Tabla 4 de U3; export models/yolo_epp.onnx (opset 17, fp32, estatico) verificado (H14)
  + models/yolo_config.json como contrato de produccion.
- F2-2.4 (CERRADA 2026-12-12, 1d8f4d1) — api/logic/association.py (funciones puras
  stdlib, 12/12 auto-pruebas); etapa persona D11 verificada; pipeline de dos etapas sobre
  80 imagenes con veredictos por persona; calibracion D12 congelada en
  models/yolo_config.json; auditoria visual y forense documentadas (H17). Contratos para
  F3: postproceso ONNX puro debera verificar paridad de veredictos contra
  resultados_u4/association_v1/, y la asociacion exige cajas en un mismo marco
  (reescalado desde letterbox 320 y 640 al marco original).
- F3 (SIGUIENTE, arranca en F3-3.1) — /predict/frame (deteccion por persona +
  veredictos), /predict/scene con cnn_scene.onnx, tracker por IoU, deque + histeresis
  k-de-n, SQLite de incidencias, medicion del efecto de la histeresis (evidencia de D3),
  medicion de RSS del contenedor en Render (cierre de H15). Redeploy en Render.
- F4 — Frontend: vista foto (CU3), video en vivo (CU1), historico (CU2), responsivo,
  alertas por color, favicon.
- F5 — Imagenes nuevas fuera del dataset + video real de obra; latencia extremo a
  extremo medida en Render; tabla de resultados para el reporte; seleccion de material
  evitando casos H17 o diapositiva de limitacion.
- F6 — Reporte U4A3.22ISC006.pdf contra la lista de cotejo criterio por criterio,
  material de apoyo, guion de demo, ensayo cronometrado, plan B sin red.

## 11. Bitacora de sesiones

- 2026-12-09 | Qwen + Takis | F0 cerrada: estructura, .gitignore, venv, requirements
  fijados, check_env confirma TF 2.21.0 y carga de cnn_final.keras (salida (None, 5)).
  Incidente: check_env.py creado fuera del repo por workspace de VS Code en U4 Final;
  corregido abriendo vigia-epp como workspace.
- 2026-12-09 | Qwen + Takis | D8/D9: GCP descartado por verificacion de pago (captura
  guardada); HF Spaces descartado por Docker/Gradio de pago; Render confirmado sin
  metodo de pago. F1 cerrada: https://vigia-epp.onrender.com live, build 36 s,
  /health 200 OK desde PC y celular, PORT inyectado 10000.
- 2026-12-09 | Qwen + Takis | D10 firmada: entrenamiento local en RTX 4060 Laptop
  (torch 2.14.1+cu126, CUDA True). Bloque 2.1 cerrado: dataset en data/ con conteos
  1124/60/20. requirements-dev.txt generado.
- 2026-12-09 | Qwen + Takis | Bloque 2.2, intentos 1 y 2: hallazgo H1 (aumento de datos
  en el grafo de servicio de U3 rompe tf2onnx) y H2 (FailedPreconditionError de TF bajo
  OneDrive). Poda verificada con diferencia 0.00e+00; intermedio mudado al temporal.
- 2026-12-10 | Qwen + Takis | Bloque 2.2 CERRADO: cnn_scene.onnx de 8.53 MB, entrada
  imagen_entrada (160,160,3), salida output_0 (5), diferencia maxima TF vs ONNX
  7.45e-06. Verificacion numerica OK.
- 2026-12-10 | Qwen + Takis | Handoff: PROYECTO.md regenerado completo y prompt de
  invocacion emitido para continuar en sesion nueva a partir del bloque 2.3.
- 2026-12-10 | Qwen + Takis | Incidente de kernel diagnosticado con baterias 3-4: H7
  (pet.exe ENOENT, reinstalacion limpia verificada). Nota CP850 en pyvenv.cfg.
- 2026-12-10 | Qwen + Takis | 2.3a CERRADA: pins y conteos 1124/60/20 OK. H8: pyyaml
  6.0.4 instalada y pineada; primer incidente de cwd (terminal en training/).
- 2026-12-10 | Qwen + Takis | 2.3b CERRADA: H9 y H10 (descarga oficial yolov8n.pt
  v8.4.0); 38/50 epocas, mejor 28, fitness 0.3275, 5.7 min; evidencia curada en
  resultados_u4.
- 2026-12-10 | Qwen + Takis | 2.3c CERRADA: H12 y H13; test en dos protocolos y
  comparacion contra Tabla 4 de U3 (celda 8); segundo incidente de cwd -> regla nueva
  en seccion 8.
- 2026-12-10 | Qwen + Takis | 2.3d CERRADA: export opset 17 fp32, H14 aceptado con
  criterio preregistrado (coords_rel 1.78e-06, scores_abs 1.40e-06, paridad 3/3);
  yolo_config.json con aceptado=True; requirements-dev.txt reconciliado (pyyaml 6.0.4,
  onnx 1.23.2, tf2onnx 1.17.0; onnxslim ausente deliberado).
- 2026-12-12 | Qwen + Takis | Cierre administrativo de 2.3: celda de aceptacion H14 en
  True, notebook guardado con salidas, PROYECTO.md regenerado con H7-H14 y reglas de
  cwd y bootstrap, commit 10287e3 pushed, /health 200. D11-A firmada para 2.4.
- 2026-12-12 | Qwen + Takis | 2.4a CERRADA con H15 (RSS v1 roto, remedido 22.6 MB):
  recall persona 11/12 y 3/3, latencia 7.4 ms, paridad H14 OK; yolo_person.onnx y
  person_config.json en repo.
- 2026-12-12 | Qwen + Takis | 2.4b CERRADA: association.py 12/12 auto-pruebas por dos
  vias de invocacion. Correcciones de celdas entregadas: desempaque GT en bateria 9 y
  filtro People en barrido D12 (KeyError), anotadas sin hallazgo nuevo.
- 2026-12-12 | Qwen + Takis | 2.4c CERRADA y BLOQUE 2.4 CERRADO (commit 1d8f4d1):
  H16 (concordancia v1 invalida int-vs-str; v2 6/14 y 9/14), D12 congelada (Gloves 0.20,
  Goggles 0.20, Hardhat 0.35, Safety Vest 0.25; excepciones Gloves/Goggles con
  desviacion RNF2 documentada), H17 (omision GT de chaleco heredada por el detector;
  auditoria cruda 6/10 bajo umbral, ajustada 10/10 sin errores geometricos).
- 2026-12-12 | Qwen + Takis | Handoff: PROYECTO.md reformateado (secciones numeradas,
  inventario corregido, bitacora depurada con hashes) y prompt de invocacion
  PROMPT_INVOCACION_U4_F3.md emitido para sesion nueva en F3-3.1.
- 2026-12-12 | Qwen + Takis | F3-3.1 CERRADA: api/inference/onnx_runner.py con
  postproceso ONNX puro (leer_bgr + letterbox cv2 + postprocess con NMS por clase),
  api/inference/pipeline.py con carga perezosa, api/main.py con endpoint
  /predict/frame JSON base64. Paridad vs resultados_u4/association_v1/veredictos_
  personas_d12.csv: C1-C4 PASS, C5 latencia mediana 68.7 ms. H18 (cv2.imread rota
  en rutas con acentos, mitigado con imdecode) y H19 (diferencia PIL vs cv2 en
  letterbox, alineado en D13 con bateria A/B de 5 imagenes diagnosticadas que
  reproduce el CSV 5/5). Contrato HTTP verificado sobre PPE-104 con veredicto
  exacto. Commit 306e5dc pushed, /health 200 en local.
- 2026-12-12 | Qwen + Takis | F3-3.2 CERRADA: api/inference/scene_classifier.py
  (NHWC [1,160,160,3], normalizacion dentro del grafo H1/H5), endpoint
  /predict/scene en api/main.py. C1 diff TF-ONNX 9.83e-07, C2 orden y rango PASS,
  C3 latencia mediana 2.0 ms. Incidente de pegado cruzado (parche de funcion sobre
  el script de prueba) corregido con reemplazo total de archivos. Observaciones
  PPE-12 (H17 heredada tambien por la CNN) y PPE-110 (divergencia escena-persona,
  limitacion U3 9.1.1) registradas para el reporte. Commit 306e5dc pushed.
- 2026-12-12 | Qwen + Takis | F3-3.3 CERRADA (HASH-A): api/logic/tracker.py (IoU
  voraz >=0.3, deque maxlen=5, k=3, max_age=5, alerta por flanco de subida) y
  test_f3_tracker.py C1-C6 PASS. Medicion D3: 14 alertas crudas a 1 con histeresis
  (92.9%). Incidente de expectativa C3 (cuadro 12 vs 11) documentado con traza de
  ventanas y control limpio; codigo sin cambios.
- 2026-12-12 | Qwen + Takis | H20: pin opencv-python-headless==5.1.0 inexistente en
  PyPI (404) provocaba build fallido en Render y deploy estancado en F1 (openapi
  solo /health, POST 405 por StaticFiles). Evidencia PyPI: version valida 5.1.0.95
  con wheels abi3 manylinux x86_64. Corregido requirements.txt a ==5.1.0.95;
  commit [350d9d0] pushed; verificacion remota de openapi y POST pendiente de pegado.
- 2026-12-12 | Qwen + Takis | H21: 500 remoto en /predict/* con build vivo y rutas
  registradas; bateria Dockerfile/.dockerignore/git ls-files confirma modelos
  ausentes de la imagen por COPY selectivo de F1. Fix: COPY models/ models/.
  Commit [HASH-C] pushed; verificacion remota de veredictos pendiente de pegado.
- 2026-12-12 | Qwen + Takis | F3-3.4 CERRADA (8cc026e): pin de hilos ORT/OpenCV a 1
  (H22) lleva regimen remoto de 6698 a 1194 ms mediana (5.6x), cumple RNF1 en free
  tier; paridad local 121/121 preservada. H15 cerrado con RSS de contenedor: idle
  73.8 / cargado 204.3 / delta 130.5 MB, headroom 307.7. Build tag f3-perf-1 permite
  detectar live sin ambiguedad. Medicion con manejo de fallo (ok/ms por llamada)
  descarta lecturas invalidas de peticiones cortadas por swap de deploy.
  2026-12-12 | Qwen + Takis | F3-3.4 CERRADA (8cc026e): pin de hilos ORT/OpenCV a 1
