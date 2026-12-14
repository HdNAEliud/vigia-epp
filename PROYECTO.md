# PROYECTO.md — VigIA EPP (Unidad 4)

| Campo | Valor |
|---|---|
| Actualizado|2026-12-14 (cierre F6-3; reporte v4 docx y pdf en repo)|
| Estado | U4 EN CURSO (F6) |
| Fase actual|F0 a F5 CERRADAS; F4 con fix f4b-2 verificado en local y live   
  (H30 cerrado)|
| Bloque siguiente|F6-2 video y capturas (operador); F6-4 guion, ensayo cronometrado y plan B (equipo); briefing de exposicion para co-expositoras|

| Repo | https://github.com/HdNAEliud/vigia-epp · rama main |
| HEAD confirmado en remoto|db4277a (cierre F6-1). Commit docs posterior a  
  5e1ab6c con arquitectura real y evidencia live: a248d64. Handoff F6-0: 6f2cda6. Cierre F6-3: [hash por confirmar con git --no-pager log --oneline -3]|      
  con  git --no-pager log --oneline -3]| | 5e1ab6c (fix f4b-2 + reorganización). Commit docs posterior con arquitectura real y evidencia live: hash [PENDIENTE: confirmar con git --no-pager log  --oneline -8] |
| Commits de referencia | 10287e3 (2.3) · 1d8f4d1 (2.4) · 34e5d5d (F3-3.1) · 306e5dc (F3-3.2) · 91d62b6 (F3-3.3) · 350d9d0 (H20) · f3f54dc (H21) · 8cc026e (F3-3.4) · 0db2a56 (docs 3.4) · e8cc2ea (F3-3.5) · 672f040 (F3) · 487a518 (F4-4.1 v1) · d9bb527 y 38dfdd6 (trío f4b-1) · f64a513 (forense F5 + arquitectura vacía) · 59b3384 (cierre verificación F4) · 5e1ab6c (fix f4b-2 + reorganización) · a248d64 (docs live + arquitectura real) · 6f2cda6 (handoff F6-0) · db4277a (cierre F6-1) · · a248d64 (docs live + arquitectura real) · 6f2cda6 (handoff F6-0) · db4277a (cierre F6-1) · [F6-3: hash pendiente] |
| No. de control | 22ISC006 = Eliud Aram Gámez Ramos |

> **SESIÓN NUEVA / OTRA IA:** lee este archivo COMPLETO antes de proponer o tocar nada.
> No recetes fases cerradas. No inventes cifras, métricas, rutas ni resultados: todo dato
> ausente se marca `[PENDIENTE]`. Documentos compañeros obligatorios (pídelos si no están
> adjuntos): `VigIA_EPP_Documento_Maestro.md`, `Guia_Proyecto_Asignatura_VCyML.pdf`,
> `Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx`, `U1A3.22ISC006.pdf`,
> `U2A3.22ISC006.pdf`, `U3A3.22ISC006.pdf`, `docs/arquitectura.md`.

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
- **Formato de entrega:** `UXA3.NoControl.pdf` (sin espacios). Valor: 40 % de la unidad,
  mínimo aprobatorio 28/40.

### 1.1 Roles U4 (definidos 2026-12-13, confirmar con el equipo antes de enviar)

| Integrante | Rol U4 | Responsabilidades |
|---|---|---|
| Eliud Aram Gámez Ramos | Coordinación técnica / arquitectura | API, frontend, notebook, video de demo, ensamblado del reporte |
| Rosa Karina Orduña Puga | Revisión técnica cruzada / co-exposición | Revisión del reporte contra lista de cotejo; lideró U3, domina la narrativa del modelo |
| Lehidy Itzarely Ibarra Reyes | Validación de evidencias / logística / co-exposición | Verificación criterio por criterio, material de apoyo, plan B sin red, ensayo |

### 1.2 Recursos de portada y reporte

- Logo institucional: `docs/assets/logo_itse.png` (8,228 B).
- Plantilla Word del operador: `docs/plantilla_reporte.docx` (4,003,911 B; estilos y
  portada propios; se abre con python-docx, no con el editor de texto).
- Formato de referencia de contenido: U3A3.22ISC006.pdf (17 páginas, tablas y figuras
  numeradas, referencias APA).

---

## 2. Entorno

### 2.1 Equipo local y rutas

- **SO:** Windows 11. **Editor:** VS Code con el workspace ABIERTO EN `vigia-epp`
  (NUNCA en la carpeta externa `U4 Final`).
- **Raíz del repo:** `C:\Users\marad\OneDrive\Desktop\9no Semestre\Machine Leearning - Cuco\Prácticas\U4 Final\vigia-epp`
- **PowerShell 5.1:** NO soporta `&&`. Usar `;` o líneas separadas. Rutas con espacios
  SIEMPRE entre comillas.
- **venv:** `.venv` (Python 3.13.4). Activar: `.venv\Scripts\Activate.ps1`.
- TensorFlow 2.21 CPU local (aviso de GPU no disponible en Windows nativo es esperado).
- **GPU local:** RTX 4060 Laptop (8 GB) + i7-13620H; torch 2.14.1+cu126, CUDA True.
- **Notebooks:** Jupyter dentro de VS Code con kernel .venv. Colab solo plan B (D10).
- ffmpeg NO instalado: metadatos de video vía Shell.Application o navegador.
- **Lectura de JSON de evidencia:** SIEMPRE `encoding="utf-8-sig"` (los resp_*.json de F5
  se escribieron con BOM desde PowerShell; json.loads con utf-8 plano falla).

### 2.2 Producción (contenedor)

- onnxruntime 1.20.1, fastapi 0.115.6, uvicorn 0.34.0, pillow 11.1.0, numpy 2.1.3,
  opencv-python-headless 5.1.0.95 (D13, pin corregido en H20). Sin TensorFlow (D5).
- Entrenamiento fijado en requirements-dev.txt (torch, torchvision, ultralytics 8.4.231,
  ipykernel, tf2onnx, onnx, opencv, pyyaml). python-docx==1.2.0 pineado (F6-3); pandas==2.2.3 y matplotlib==3.10.0 pineados (F6-1).

### 2.3 Nube

- Render Web Service free, SIN método de pago. 0.1 CPU / 512 MB. Duerme tras ~15 min sin
  tráfico: despertar con petición HTTP antes de capturas, pruebas o demo (D7).
- Health check de plataforma GET /health cada 5 s. PORT inyectado 10000.
- Auto-deploy desde GitHub en cada push a main; verificar live con campo build de /health
  y marcador de frontend (D16), nunca durante el swap.

### 2.4 Datos

- Dataset Roboflow Universe "PPE Detection" (CC BY 4.0), YOLOv8, 5 clases en orden:
  Gloves, Goggles, Hardhat, People, Safety Vest. Splits 1124/60/20 en data/ (ignorada).
- URL APA: https://universe.roboflow.com/jerry-d0irw/ppe-detection-mabqa
- Foto y video propios (F5) capturados con teléfono; re-encuadre vertical en editor gratuito.

---

## 3. Estado de fases

| Fase | Contenido | Estado |
|---|---|---|
| U1 | Planeación, requisitos, dataset, TDA, roles | CERRADA (2026-09-10) |
| U2 | Baseline MLP + comparación de nube | CERRADA (2026-10-15) |
| U3 | CNN MobileNetV2 + fine-tuning + comparación | CERRADA (2026-11-12) |
| F0 | PROYECTO.md, estructura, entorno, check_env | CERRADA 2026-12-09 |
| F1 | API mínima + Docker + deploy Render | CERRADA 2026-12-09 |
| F2-2.1 | Dataset en data/ con conteos verificados | CERRADA 2026-12-09 |
| F2-2.2 | CNN de U3 a ONNX podada y verificada | CERRADA 2026-12-10 |
| F2-2.3 | Notebook entrenamiento YOLOv8n local | CERRADA 2026-12-10 (10287e3) |
| F2-2.4 | Asociación EPP-persona con pruebas | CERRADA 2026-12-12 (1d8f4d1) |
| F3-3.1 | /predict/frame, ONNX puro, paridad 121/121 | CERRADA 2026-12-12 (34e5d5d) |
| F3-3.2 | /predict/scene cnn_scene.onnx (D2) | CERRADA 2026-12-12 (306e5dc) |
| F3-3.3 | Tracker IoU + deque + histéresis (D3) 14 a 1 | CERRADA 2026-12-12 (91d62b6) |
| F3-3.4 | Pin de hilos bajo cuota CFS; RSS contenedor | CERRADA 2026-12-12 (8cc026e) |
| F3-3.5 | Sesiones + SQLite (D6, RF4) | CERRADA 2026-12-12 (e8cc2ea) |
| F3 | API completa live build f3-ses-1 | CERRADA 2026-12-12 (672f040) |
| F4-4.1 | Foto CU3 stateless | CERRADA 2026-12-13 (re-smoke V2/V3/V4 f4b-1) |
| F4-4.2 | Video CU1 tres fuentes, alertas por flanco | CERRADA 2026-12-13 (W5, W6, W6r2; H30 fix f4b-2; K1-K6 local y L1-L3 live) |
| F4-4.3 | Histórico CU2 | CERRADA 2026-12-13 (X2, X3, X3r2, X5, X6) |
| F4-4.4 | Polish y plan B sin red | CERRADA 2026-12-13 (V5@375, T1 claro, Y1; pulidos cosméticos pendientes) |
| F4 | Frontend web completo | CERRADA 2026-12-13 (59b3384 + 5e1ab6c + docs live; f4b-2 en producción) |
| F5 | Datos y video reales + métricas | CERRADA 2026-12-13 (f64a513; C3 FAIL como H27; H28, H29) |
| F6-0 | Datos administrativos, logo, plantilla, esquemas | CERRADA 2026-12-13 |
| F6-1 |Notebook paralelo notebooks/U4A3_proyecto.ipynb|CERRADA 2026-12-14 (db4277a)|
| F6-2 | Video de demo <=5 min + capturas frescas | PENDIENTE (operador, en paralelo) |
| F6-3 | Reporte docs/U4A3.22ISC006.pdf sobre plantilla|CERRADA 2026-12-14 (commit [hash F6-3]); docx 10,189,565 B y pdf 26 paginas exportados con Word|
| F6-4 | Guion, ensayo cronometrado, plan B (equipo) | PENDIENTE |

---

## 4. Decisiones técnicas firmadas

### 4.1 Heredadas de U1-U3 (NO se rediscuten)

- Recall prioritario sobre precisión para "sin EPP" (Doc. Maestro 3.3).
- RF2: detectar por separado casco, chaleco y guantes.
- Web responsiva primero; sin app móvil nativa.
- Multi-etiqueta: sigmoide + binary_crossentropy.
- Sin identificación biométrica (RNF4).

### 4.2 Unidad 4

- **D1 —** Dos etapas: YOLOv8n fine-tuneado imgsz 640 + asociación geométrica EPP->persona.
  Justificación: Tabla 1 de U3 (guante 28.25 px a 160 vs 113.00 px a 640).
- **D2 —** CNN de U3 como clasificador de escena /predict/scene y respaldo sin personas.
- **D3 —** Sin LSTM/GRU. Memoria temporal explícita: tracker IoU + deque + histéresis k-de-n.
  Tres argumentos: sin secuencias etiquetadas; parpadeo se resuelve en aplicación; auditable
  ante NOM-017-STPS-2001. Medido: 14 alertas crudas a 1 (92.9 %); k-de-n cuenta violaciones
  en ventana, no consecutivas.
- **D4 —** Un contenedor FastAPI+Uvicorn sirve API y estáticos mismo origen; HTML+JS vanilla;
  getUserMedia+canvas.
- **D5 —** Producción con ONNX Runtime; contenedor sin TensorFlow ni torch.
- **D6 —** Incidencias en SQLite del contenedor; FS de Render efímero entre reinicios
  (confirmado empíricamente). Firestore opcional, por defecto NO (trabajo futuro).
- **D7 —** Free duerme ~15 min: despertar con petición antes de capturas/pruebas/demo.
- **D8 —** HF Spaces descartado (Docker/Gradio de pago). Evidencia pendiente de copiar.
- **D9 —** Render free sin tarjeta; plan B PythonAnywhere+a2wsgi no fue necesario.
- **D10 —** Entrenamiento oficial LOCAL en RTX 4060; Colab plan B y ruta sin GPU.
- **D11 —** Localizador de personas: YOLOv8n COCO ONNX estático 320, clase 0, conf 0.25.
  Recall cobertura 11/12 valid y 3/3 test; 7.4 ms; delta RSS 22.6 MB.
- **D12 —** Umbrales congelados sobre valid: Gloves 0.20, Goggles 0.20, Hardhat 0.35,
  Safety Vest 0.25; iou_nms 0.45; conf_persona 0.25. Excepciones sin piso Gloves/Goggles con
  desviación RNF2 documentada. Test evaluado una sola vez. NO se mueven ante H27.
- **D13 —** Letterbox de producción con cv2 INTER_LINEAR + copyMakeBorder 114 (paridad con
  ultralytics). opencv-python-headless==5.1.0.95.
- **D14 —** Azul institucional + naranja acento; tres estados de tema persistidos; veredicto
  verde #16a34a / rojo #dc2626; contrastes claro 17.85/3.30/4.83 y oscuro 14.40/5.15/3.51;
  táctiles >=44 px.
- **D15 —** Traducción solo en presentación; ontología canónica en API, CSV y reporte.
- **D16 —** Contrato de versión de frontend: meta vigia-build, VERSION, cabecera css, ?v=,
  vigía de arranque y criterio de integridad. Marcador vigente: f4b-2 (5e1ab6c).
- **D17 —** Sin Tailwind CDN; styles.css autosuficiente; habilita plan B sin red.
- **D18 —** Demo en vivo con cámara de laptop como gancho (persona 70-80 % del alto, cámara
  fija); narrativa que trabaja CON H27 (Falta Guantes y UNA alerta; quitar/agregar casco);
  cierre con PPE-104 verde y Histórico. Video vertical 1080x1440 como material y seguro.
  Exposición y guion: Rosa Karina y Lehidy. Video de demo tope 5 min, grabado por Eliud.
- **D19 —** Reporte U4 ampliado por decision del equipo 2026-12-13: figuras identificadas
  con fuente y significado y espaciado 1.5; sustituye la restriccion de dos figuras de F6-0
---

## 5. Hallazgos documentados (material del reporte U4)

### 5.1 Exportación, entorno y toolchain (H1-H10)

- **H1 —** Aumento de datos dentro del grafo de servicio de U3 rompe tf2onnx
  (INVALID_GRAPH); poda verificada 0.00e+00; TF vs ONNX final 7.45e-06; cnn_scene 8.53 MB.
- **H2 —** TF 2.21 en Windows falla con rutas relativas anidadas bajo OneDrive;
  intermedios al temporal del SO con ruta absoluta.
- **H3 —** Render inyecta PORT=10000; config lo respeta.
- **H4 —** Aviso pip sse-starlette = instalar fuera del venv; corregido activando .venv.
- **H5 —** Capas U3 en orden; entradas/salidas ONNX imagen_entrada -> output_0.
- **H6 —** GCP descartado por pago (captura guardada); HF descartado (captura pendiente);
  Render sin método de pago. Costo cero sostenido con evidencia.
- **H7 —** pet.exe ENOENT (instalación incompleta de ms-python.python); reinstalación
  limpia verificada. Mojibake CP850 en pyvenv.cfg cosmético.
- **H8 —** pyyaml transitiva sin pin; instalada 6.0.4 y pineada; onnx 1.23.2, tf2onnx 1.17.0;
  onnxslim ausente deliberado (simplify=False).
- **H9 —** ultralytics no autodescarga stems locales; attempt_download_asset explícito.
- **H10 —** Nombre canónico yolov8n.pt; yolo8n.pt no existe y falla silencioso.

### 5.2 Datos, calibración y calidad de GT (H11-H17)

- **H11 —** Desbalance: Goggles 1 valid / 0 test; People débil en valid. Propiedad del dataset.
- **H12 —** box.map50/map escalares; arreglos por clase son box.ap50/ap.
- **H13 —** People no operativa en test (mAP50 0.008); resuelto con D11.
- **H14 —** torch vs ORT: coords_rel 1.78e-06, scores_abs 1.40e-06, paridad 3/3; aceptado
  bajo criterio preregistrado; desactivar optimizaciones no reduce (orden float32).
- **H15 —** RSS v1 roto (ctypes sin prototipos) pasaba vacuo; remedido 22.6 MB local;
  cerrado con contenedor: idle 73.8 / cargado 204.3 / delta 130.5 MB.
- **H16 —** Concordancia GT v1 inválida (int vs str); v2: 6/14 pre y 9/14 con D12; causas
  residuales detector_miss, gt_parcial, detector_fp no distinguible.
- **H17 —** Omisión GT de Safety Vest (PPE-12, PPE-170, PPE-202; chaqueta gris PPE-441);
  el detector la hereda (sin caja ni a conf 0.10); auditoría cruda 6/10 (9/13 personas),
  ajustada 10/10 sin errores geométricos; ambos números al reporte. CNN de escena hereda
  la omisión (PPE-12 Safety Vest 0.0198): propiedad del dataset. Mitigación fuera de alcance.

### 5.3 Producción, despliegue y medición (H18-H26)

- **H18 —** cv2.imread con rutas no ASCII devuelve None en Windows; mitigación bytes+imdecode.
- **H19 —** PIL vs cv2 en letterbox: volteos de confianza 0.05-0.10; producción usa cv2 (D13).
- **H20 —** Pin por cv2.version (5.1.0) inexistente en PyPI; build fallido y deploy estancado
  en F1 con /health 200; corregido ==5.1.0.95. Pinear por versión de distribución.
- **H21 —** COPY selectivo de F1 dejó modelos fuera de la imagen; 500 remoto con 200 local;
  fix COPY models/.
- **H22 —** Pools de hilos sobre-suscritos bajo cuota CFS: 6698 ms; un hilo por sesión:
  1194 ms mediana (5.6x), cumple RNF1; paridad 121/121 preservada.
- **H23 —** Estado residual entre corridas con session_ids fijos hace fallar/pasar pruebas
  vacuamente; run_id único por corrida; k-de-n cuenta violaciones en ventana.
- **H24 —** BUILD_TAG constante no distingue deploy de frontend; marcador propio (D16).
- **H25 —** SHA256 crudo Windows vs blob LF da falso positivo (CRLF); identidad por marcador.
- **H26 —** Reemplazo parcial index nuevo/app viejo: TypeError en null y página sin estilos;
  contrato de versión + fallo visible (D16). V5 detectó 40 px FAIL real, corregido a 44.

### 5.4 Datos nuevos, video y frontend (H27-H30)

- **H27 —** Domain gap de Gloves en dato nuevo: concordancia guantes 2/12, veredicto 8/12
  (F5-C3 FAIL). Barrido: 0.20 2/12, 0.10 2/12, 0.05 6/12, 0.01 9/12. Descomposición: colapso
  de confianza (cajas presentes conf 0.0536-0.0818), miss total 3, asociación img_010
  (conf 0.3042 no asignado), falso positivo contenido img_011 (conf 0.3003). Escala
  descartada (altos 130.1-346.8 px canónicos). Causa: apariencia fuera de distribución
  (nitrilo azul marino, puño blanco, exterior). NO se mueven D12 ni asociación. Demo: casco
  y chaleco para dato nuevo; guantes positivos con PPE-104/PPE-110 Espejo F6-1: concordancia 
  cruda pre-asociación [2,2,6,7]; el 9/12 de 0.01 es lectura a nivel persona (espurias GT-no sin asignar);
  a 0.20 ambas lecturas 2/12. Altos canónicos 130.1-346.8 px = cajas con conf >= 0.05.
- **H28 —** Video horizontal 1280 px: letterbox limitado por ancho (r=0.5) deja persona
  ~323-337 px en tensor vs ~548-623 de fotos verticales; cuadros base leídos no compliant.
  Mitigación validada: vertical 1080x1440 (persona 1122 px en marco 960x1280, ~561 en tensor).
- **H29 —** Transiciones y cámara en mano: veredictos vacilantes no representativos
  (casco en mano fuera de caja, oclusión de chaleco por brazos, desenfoque). Cámara fija y
  segmentos quietos para demo. Flanco e histéresis correctos en todas las corridas.
- **H30 —** Carrera propia en arranque de cámara (CERRADA 2026-12-13, fix f4b-2). begin()
  llamaba stop() después de que startCam asignara el stream nuevo: pistas recién adquiridas
  detenidas, lienzo negro con contador subiendo, AbortError de v.play(). Aislamiento E1-E3
  (Cámara Windows y WebRTC neutra estables; InPrivate igual) y lectura 169-221 confirman.
  Fix: stop() antes de adquirir, asignación después, begin(el,label,true), catch con stop().
  K1-K6 local PASS (108 cuadros, 139 ms). L1-L3 live PASS (integridad f4b-2; video 6 cuadros,
  1 alerta por flanco, 1282 ms; Detener libera). Marcadores f4b-2 en trío y ?v= (D16).
-  **H31 —** Colapso de confianza Hardhat en dato nuevo (espejo F6-1): 3 fallos de casco en imágenes 
  completas (img_002, img_003, img_004) con conf bajo D12 0.35 (dos sin caja ni a 0.20; una con caja 
  en [0.20, 0.35)); cero misses totales a conf 0.01; misma familia de apariencia fuera de distribución 
  que H27; sin movimiento de umbrales.

---

## 6. Inventario de artefactos

### 6.1 En el repo (Git)

- **API:** api/config.py (BUILD_TAG), api/main.py (/health, /predict/frame, /predict/scene,
  /incidencias, /incidencias/{id}/evidencia, estáticos), paquetes api/*, Dockerfile con
  COPY models/, .dockerignore, requirements.txt, requirements-dev.txt, check_env.py,
  check_onnx.py, export_cnn_onnx.py, PROYECTO.md.
- **Inferencia:** onnx_runner.py (cv2, pin hilos), pipeline.py, scene_classifier.py,
  sessions.py (tope 32, idle 600 s, encode_jpeg).
- **Lógica:** association.py (12/12), tracker.py (IoU voraz, deque, k-de-n, flanco).
- **Store:** incidents.py (SQLite portable + WAL, evidencia BLOB).
- **Pruebas:** test_f3_parity.py, test_f3_scene_parity.py, test_f3_tracker.py,
  test_f3_sessions.py, diagnostico_resize.py, diagnostico_personas.py,
  diagnostico_f5_guantes.py.
- **Modelos:** cnn_scene.onnx (8,944,633 B), yolo_epp.onnx (12,750,257 B), yolo_person.onnx
  (12,698,162 B), yolo_config.json (D12, aceptado=True), person_config.json,
  config_despliegue.json.
- **Frontend f4b-2:** web/index.html, web/app.js, web/styles.css (marcadores y ?v=f4b-2).
- **Notebooks:** training/train_yolo.ipynb y training/person_stage.ipynb con salidas.
- **Evidencias:** resultados_u4/evidencia_alta_gcp_requerimiento_pago.png;
  yolo_train_v1/ (args.yaml, results.csv, results.png); yolo_test_v1/
  (per_class_test_conf05.csv, metrics_test.json, confusion_matrix.png, BoxPR_curve.png);
  person_stage_v1/metrics.json; association_v1/ (veredictos_personas.csv,
  veredictos_personas_d12.csv, resumen.json, resumen_d12.json, concordancia_gt.json,
  concordancia_gt_d12.json, calibracion_valid.json, descomposicion_veredictos.json,
  auditoria/, auditoria_d12/, diagnostico/);
  f4_4_1/ (health_00/01/02.json, app_remoto_487a518_lf.js, ppe110_remote.json,
  v6_stateless_control.json, evidencia_f4b1_1689_oscuro.json,
  evidencia_f4b1_1697_oscuro_r1.json, evidencia_f4b1_375px_claro.json,
  evidencia_f4b1_400_claro..json, captura_y1_offline_foto.png,
  captura_y1_offline_historico.png, 15 capturas genéricas de 59b3384);
  f5_reales/ (ground_truth.csv, resultados_f5.csv, canonical/ 12 jpg, resp_*.json 12 con
  BOM, forense_guantes.json);
  f4_4_2/ (evidencia_f4b2_local.json, Captura de pantalla 2026-12-12 221157.png,
  evidencia_f4b2_live.json y capturas live del commit docs).
- **Documentación:** docs/arquitectura.md con contenido REAL (135 líneas) commiteado en el
  commit docs posterior a 5e1ab6c; el blob de f64a513 estaba vacío (e69de29) y quedó
  corregido. Encabezado actualizado a f4b-2 / f3-ses-1 / 5e1ab6c.
- **Portada:** docs/assets/logo_itse.png; docs/plantilla_reporte.docx.
- **Reporte U4**: generar_reporte_u4.py (v2 reproducible), docs/U4A3.22ISC006.docx
  (10,189,565 B) y docs/U4A3.22ISC006.pdf (26 paginas, export Word con indice
  actualizado). Figuras canonicas en resultados_u4/f6_figuras/: fig_f1_app.png,
  fig_f5_local_f4b2.png, fig_f6_y1_offline_foto.png, fig_f7_y1_offline_historico.png,
  fig_f6_latencias_f5.png, fig_f6_barrido_h27.png.

### 6.2 Fuera de Git (pesados o ignorados)

- models/cnn_final.keras, data/ + labels.cache, models/saved_model_final/.
- Corridas YOLO en C:\Users\marad\AppData\Local\Temp\vigia_yolo (H2).
- BD local %TEMP%\vigia_incidencias.db; Render /tmp (efímera, D6).
- Originales F5 en "..\Fotos - muestras": 13 jpg + video horizontal 62,859,406 B SHA256
  5252F60CC50A5A278D3B43DBF81A3E337612630232651A78848282139245EBC9 + re-export vertical
  1080x1440 [PENDIENTE: SHA256 y duración; video_metadata.txt].
- Auxiliares no versionados por decisión: medicion_f5.ps1, recon_f6.py, recon_f6b.py
  (reconocimiento de esquemas; la reproducibilidad vive en el notebook y las baterías).

### 6.3 Por generar

- Video de demo <=5 min y capturas frescas (F6-2); guion, ensayo y plan B (F6-4, equipo).
- resultados_u4/f5_reales/video_metadata.txt (SHA256 y duracion del vertical).
- Briefing de exposicion para co-expositoras (insumo de diapositivas y guion).

### 6.4 Nota de unidades

Logs de ultralytics/TF reportan MiB como MB; inventario en bytes (cnn_scene 8.53 MiB,
yolo_epp 12.16 MiB, yolo_person 12.11 MiB).

### 6.5 Métricas de referencia U3 (test 20, umbral 0.5)

Gloves P 1.0000 R 0.8333 F1 0.9091 (6) | Goggles 0 (0, no evaluable) | Hardhat 0.7333/
0.8462/0.7857 (13) | People 0 (2) | Safety Vest 0.8889/0.8000/0.8421 (10). Micro P 0.8276
R 0.7742 F1 0.8000. val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018. CPU 92.8 ms;
extremo a extremo 97.1 ms.

### 6.6 Métricas U4 acumuladas

- Build Render 36 s; pip install 13 s. TF vs ONNX cnn 7.45e-06; poda 0.00e+00.
- YOLOv8n: 38/50 épocas, mejor 28, fitness 0.3275, 5.7 min, batch 16, imgsz 640, semilla 42.
- Valid: P 0.5111 R 0.6283 mAP50 0.5414 mAP50-95 0.3046.
- Test ultralytics: P 0.9337 R 0.5659 mAP50 0.6663 mAP50-95 0.3954.
- Test protocolo fijo: micro P 0.7250 R 0.6591 F1 0.6905 (TP 29 FP 11 FN 15); macro 4 clases
  0.5653; macro 5 (Goggles=0) 0.4522 vs 0.5074 U3. Por clase: Gloves 1.000/0.900/0.947 (10);
  Hardhat 0.579/0.733/0.647 (15); People 0/0/0 (3); Safety Vest 0.818/0.562/0.667 (16).
- Persona 2.4a: 11/12 y 3/3; 7.4 ms (320), 28.2 ms (640); RSS 22.6 MB.
- Asociación 2.4c: 121 personas en 71/80; cumplidas 4 con D12; GT-matchable miss chaleco 0
  y guantes 0; concordancia 9/14 (6/14 pre); auditoría 6/10 cruda, 10/10 ajustada (H17).
- F3-3.1: paridad 121/121; 68.7 ms en proceso; humo PPE-104 291 ms.
- F3-3.2: TF-ONNX 9.83e-07; 2.0 ms; PPE-12 hereda H17; PPE-110 diverge escena/persona.
- F3-3.3: 14 crudas a 1 (92.9 %); confirmación cuadro 11 mixta / 12 limpia; max_age 5.
- F3-3.4: 6698 a 1194 ms (5.6x); RSS idle 73.8 / cargado 204.3 / delta 130.5 / headroom 307.7.
- F3-3.5: sostenida 1 alerta f2; compliant 0; parpadeo 0; frontera 1 alerta f4; JPEG 155073 B.
- Remoto F3 (f3-ses-1): rss 86.0 idle; 3 cuadros no compliant 1 alerta f2 [Hardhat];
  evidencia 155073 B; stateless PPE-104 exacto; bbox PPE-110 coincide con CSV; D6 empírica.
- F4 f4b-1: 14 criterios PASS a 400 px; V6 no vacuo x3 (RSS 79.8->209.2->210.4 etc.,
  alerts [0,0,1], +1/+1); V2/V3/V4 en 487a518 (1.94 s primera, 1.26 s régimen).
- Cierre verificación F4 (59b3384): re-smoke V2/V3/V4 (1340/1375 ms); V5@375 y T1 claro
  17.85/3.30/4.83; W5/W6/W6r2; X2-X6 y X3r2 (3 de 3); Y1 offline (consola 5 = fallidas 5,
  recuperación sin recarga). FAIL de protocolo documentados como ronda 1.
- F5: 12 fotos + 2 personas + video; GT antes del modelo; casco 9/12 (5/8 y 4/4), chaleco
  10/12 (8/10 y 2/2), guantes 2/12 (0/10 y 2/2), veredicto 8/12; recall "sin EPP" 8/8,
  precisión 8/12, cero falsos "cumple"; latencia 12/12, primera 2518 ms, régimen mediana 1297 max 1508 (F6-1: el 1322 original era
  mediana de ordenados sin el mínimo, no sin la primera llamada); video vertical 1 alerta id=3 pista 0 cuadro 3; W1-W4 PASS.
- Fix f4b-2 local: K1 108 cuadros, 139 ms, incidencias 13 y 14; K2-K6 PASS; marcadores 6/2/1.
  Incidencia 18 (video, pista 0, cuadro 3, [Gloves], bbox ~1082 px en marco 1280) = H27 en
  dirección segura, no acierto de GT.
- Fix f4b-2 LIVE (L1-L3): integridad f4b-2/f4b-2/cargado, V1 consola 0, pastilla f3-ses-1 /
  199.1; video 6 cuadros, 1 alerta, 1282 ms; Detener libera. V6.2 del export live FAIL por
  protocolo (foto compliant PPE-104 cargada al exportar; control del arnés reutiliza la
  imagen de Foto): [0,0,0] y +0/+0. NO es regresión: backend f3-ses-1 sin cambios y el
  flanco quedó probado en 02:10, en tres reproducciones F4 y en video.alertas=1 del mismo
  export. Fragilidad del arnés documentada, no defecto del producto.
- F6-0: esquemas de artefactos reconocidos (recon_f6/recon_f6b); plantilla renombrada a
  docs/plantilla_reporte.docx (4,003,911 B); logo docs/assets/logo_itse.png (8,228 B).

### 6.7 Esquemas reconocidos para el notebook (F6-1)

- ground_truth.csv: archivo, casco, chaleco, guantes, nota (12 filas; si/no).
- resultados_f5.csv: archivo, ok, ms, exif, sensor, envio, personas, compliant, falta,
  gt_casco, mod_casco, ac_casco, gt_chaleco, mod_chaleco, ac_chaleco, gt_guantes,
  mod_guantes, ac_guantes, ac_veredicto (12 filas; ac_* como 1/0).
- forense_guantes.json: lista de 48 {conf, archivo, n_total, n_gloves, conf_max_gloves,
  altos_gloves_px, clases}.
- metrics_test.json: protocolo, split, imagenes, por_clase (lista de dicts con clase, gt,
  tp, fp, fn, precision, recall, f1; Goggles con nulls), ultralytics_test
  (metrics/precision(B), metrics/recall(B), metrics/mAP50(B), metrics/mAP50-95(B)).
- per_class_test_conf05.csv: clase, gt, tp, fp, fn, precision, recall, f1 (5 filas).
- veredictos_personas_d12.csv: split, imagen, persona, box, presente, faltante, cumple,
  epp_asignadas (121 filas; presente/faltante con |).
- resumen_d12.json: imagenes 80, imagenes_con_personas 71, personas 121, cumplidas 4,
  incumplidas 117, epp_no_asignadas 19, faltantes {Hardhat 52, Safety Vest 77, Gloves 105},
  umbrales D12.
- concordancia_gt_d12.json: acuerdos 9, desacuerdos (lista con imagen/veredicto/gt/causas),
  personas_gt_sin_deteccion, causas, umbrales.
- resp_*.json (12, CON BOM): frame_id, session_id, persons (person_index, bbox, present,
  missing, compliant, epp_indices), alerts, unassigned_epp, metadata (width, height,
  n_persons).
- Histéresis 14 a 1: re-ejecutar test_f3_tracker.py por subprocess y capturar conteos;
  no depende de firmas internas del tracker.

---

## 7. Rúbrica U4 (40 pts, mínimo 28) y fase que la responde

| # | Criterio | Pts | Estado |
|---|---|---|---|
| 1|Entrega puntual del proyecto completo|2|CERRADO: PDF exportado y commiteado 2026-12-14 (F6-3)|
| 2 | Modelo final integrado (+ RNN si aplica) | 4 | CERRADO: D1+D11+D12+D13; D3 medida; D2; sin LSTM/GRU justificado |
| 3 | Modelo/API desplegado en la nube | 5 | CERRADO: live f3-ses-1 |
| 4 | Arquitectura de despliegue documentada | 3 | CERRADO: docs/arquitectura.md con contenido real (commit docs post-5e1ab6c) |
| 5 | Aplicación web/móvil funcional | 5 | CERRADO: F4 con f4b-2 live (L1-L3) |
| 6 | Probado con datos reales o nuevos | 3 | CERRADO: F5; C3 FAIL como H27 con causa y mitigación |
| 7 | Material de apoyo preparado | 3 | F6-2 (video <=5 min, capturas, video vertical) |
| 8 | Demostración en vivo | 4 | F6-4 (D18; plan B video y foto) |
| 9 | Expone con claridad | 3 | F6-4 (equipo) |
| 10 | Responde con dominio | 3 | F6-4 (H17/H27/H28/H29/H30, D3) |
| 11 | Trabajo en equipo consistente | 5 | Roles U4 en 1.1; revisión cruzada F6-3/F6-4 |

---

## 8. Reglas del agente

### 8.1 Tono y idioma
- Académico objetivo. CERO emojis en reportes, documentación y código; solo en chat.
- Español técnico latinoamericano, sin relleno.

### 8.2 Entorno y comandos
- PowerShell `;` no `&&`; rutas con espacios entre comillas; Get-Location antes de rutas
  relativas (seis incidentes históricos de cwd).
- Intermedios al temporal del SO (H2); evidencia ligera y reproducible al repo; originales
  pesados fuera con ruta y SHA256.
- Solo herramientas gratuitas. python-docx se instala en .venv y se pinea (lección H8).
- JSON de evidencia con utf-8-sig (BOM de PowerShell).

### 8.3 Medición y criterios
- No inventar cifras; `[PENDIENTE]` si falta.
- Criterios preregistrados ANTES de ver números; si falla, batería forense, no mover umbral.
- Sesiones con estado: run_id único o reinicio entre corridas (H23).
- Controles >=44 px; video de demo con persona >=70-80 % del alto y cámara fija (H28/H29).

### 8.4 Deploy e identidad
- No medir durante swap; confirmar build de /health; ok/ms por llamada.
- Pinear por versión de distribución (H20); inventario runtime contra Dockerfile (H21).
- Identidad por marcador e integridad index/app/css, no SHA256 crudo (H25) ni BUILD_TAG (H24);
  subir ?v= en los tres archivos en el mismo commit (H26/D16).
- Verificación funcional in-page con export JSON (no snippets de consola).

### 8.5 Notebook y cierre de bloques
- Bootstrap autocontenido por sub-bloque; nada depende de kernels anteriores.
- Reporte y notebook en paralelo al código, no al final.
- Bloques pequeños: propósito, código, verificación con evidencia; cerrar antes de abrir.
- No contradecir sección 4. Al cerrar bloque: sección 3 + bitácora + commit.
- Handoff: PROYECTO.md regenerado completo + prompt de invocación adjunto.

---

## 9. Pendientes abiertos

- [x] Hash del commit docs posterior a 5e1ab6c confirmado: a248d64.
- [ ] video_metadata.txt: SHA256 y duración del vertical (Shell.Application; ffmpeg ausente).
- [x] F6-1 notebook con salidas; figuras en resultados_u4/f6_figuras/.
- [ ] F6-2 video <=5 min + capturas frescas; renombrar solo las capturas citadas como figura.
- [x] F6-3 reporte .docx y .pdf sobre plantilla; python-docx==1.2.0 pineado.
- [ ] F6-4 guion y ensayo cronometrado (Rosa Karina y Lehidy); plan B sin red y de demo.
- [ ] Copiar captura del requerimiento PRO de HF a resultados_u4 (H6).
- [ ] Firestore: por defecto NO, trabajo futuro (D6).
- [ ] Mitigaciones H17/H27 fuera de alcance U4; trabajo futuro en el reporte.
- [ ] Confirmar roles 1.1 con el equipo antes de enviar el reporte.

---

## 10. Roadmap por fase

| Fase | Estado | Commit | Resumen |
|---|---|---|---|
| F2-2.3 | CERRADA 2026-12-10 | 10287e3 | train_yolo.ipynb; test dos protocolos; export ONNX H14 |
| F2-2.4 | CERRADA 2026-12-12 | 1d8f4d1 | association 12/12; D11; D12; auditoría H17 |
| F3 | CERRADA 2026-12-12 | 672f040 | API completa; paridad; D3 medida; H22; SQLite; live f3-ses-1 |
| F4 | CERRADA 2026-12-13 | 59b3384 + 5e1ab6c + docs live | CU1/CU2/CU3; verificación completa; H30 fix f4b-2 local y live |
| F5 | CERRADA 2026-12-13 | f64a513 | Datos propios; H27/H28/H29; recall sin EPP 8/8 |
| F6-0| CERRADA 2026-12-13|6f2cda6|Fechas, roles, logo, plantilla, esquemas|
| F6-1|CERRADA 2026-12-14|db4277a|Notebook espejo con salidas; 2 figuras; reconciliaciones; H31|
| F6-3|CERRADA 2026-12-14|[hash]|Reporte ampliado docx y pdf; generador v2; D19|
| F6-2, F6-4|PENDIENTE|—|Video y capturas; guion, ensayo y plan B|

---

## 11. Bitácora de sesiones

- **2026-12-09 |** F0; D8/D9 y F1 (Render live, build 36 s); D10 y 2.1; 2.2 intentos 1-2 (H1, H2).
- **2026-12-10 |** 2.2 cerrado (7.45e-06); handoff; H7; 2.3a (H8); 2.3b (H9, H10); 2.3c (H12,
  H13); 2.3d (H14).
- **2026-12-12 |** Cierre 2.3 (10287e3); 2.4a (H15); 2.4b; 2.4c (H16, D12, H17; 1d8f4d1);
  handoff F3; F3-3.1 (34e5d5d, H18, H19, D13); F3-3.2 (306e5dc); F3-3.3 (91d62b6); H20
  (350d9d0); H21 (f3f54dc); F3-3.4 (8cc026e, 0db2a56); F3-3.5 (e8cc2ea) y F3 (672f040);
  evidencia remota; F4-4.1 especificada; handoff F4; F4-4.1 parcial (487a518, H24, H25);
  V6 no vacuo x3; F4 ampliada (D14, D15, D17, H26; d9bb527, 38dfdd6).
- **2026-12-13 |** F5 captura y medición (H27, encuadre de seguridad); F5 video (H28, H29,
  D18); handoff F6; cierre verificación F4 (59b3384) con batería H30 E1-E6 y fix f4b-2
  local (K1-K6); incidencia 18 como H27 dirección segura.
- **2026-12-13 (tercera) |** Reorganización estructural de PROYECTO.md (secciones 1-11,
  tabla de fases reparada, inventario corregido) commiteada en 5e1ab6c junto con el fix.
- **2026-12-13 (cuarta) |** Confirmación live f4b-2: L1-L3 PASS (integridad f4b-2, video 6
  cuadros 1 alerta 1282 ms, Detener libera). V6.2 del export FAIL por protocolo (foto
  compliant cargada), no regresión. Hallazgo: docs/arquitectura.md commiteado vacío en
  f64a513 (blob e69de29); contenido real de 135 líneas commiteado en el commit docs
  posterior (hash pendiente de confirmar); criterio 4 realmente satisfecho ahí.
- **2026-12-13 (quinta) |** F6-0: entrega 2026-12-14 y expo 2026-12-16; 22ISC006 = Eliud;
  roles U4 propuestos (1.1); logo recibido; plantilla con doble extensión renombrada a
  docs/plantilla_reporte.docx; recon de esquemas (BOM en resp_*.json -> utf-8-sig);
  video de demo tope 5 min a cargo del operador; reporte sobre plantilla con dos figuras.
- **2026-12-13 (sexta) |** HANDOFF FINAL: PROYECTO.md regenerado con estados live, F6-0,
  esquemas 6.7 y pendientes depurados; PROMPT_INVOCACION_U4_F6_CIERRE.md emitido para la
  sesión que ejecuta F6-1 a F6-4 (notebook, video, reporte, ensayo).
- **"2026-12-14 (séptima) |** F6-1 cerrado: notebook espejo con salidas (celdas 1-8, 6b,
  7b y notas); figuras fig_f6_latencias_f5.png y fig_f6_barrido_h27.png; espejos PASS: F5
  por elemento (9/10/2/8 de 12), encuadre 8/8 y 8/12 con 0 FN, latencias 2518/1297/1508,
  barrido H27 crudo [2,2,6,7] reconciliado con lectura persona, test U4 vs U3 (micro 0.7250/0.6591/0.6905),
  asociación 121/4/117/19 y 9/14 con causas, histéresis 14 a 1 (92.9 %); corrección documental
  mediana régimen 1297; H31; auditoria_d12 sin json (6/10 y 10/10 quedan como documentados H17); 
  pines pandas/matplotlib."
- **2026-12-14 (octava) |** F6-3 cerrado: generar_reporte_u4.py v2 sobre plantilla (portada U4
con fecha 14/12/2026, cuerpo U1 eliminado, estilos propios); 182 parrafos, 13 tablas y
8 figuras identificadas con fuente (D19); espaciado 1.5 y salto de pagina por seccion;
docx 10,189,565 B; PDF 26 paginas exportado con Word. El indice de la plantilla vive en
un content control (w:sdt) fuera de doc.paragraphs: Word lo actualizo al exportar y quedo
con la paginacion U4 correcta; no se elimina desde python-docx. Capturas citadas con
copia canonica en f6_figuras. Pin python-docx==1.2.0. Hash docs live confirmado a248d64;
handoff F6-0 6f2cda6; F6-1 db4277a. Pendientes: F6-2 video y capturas, F6-4 ensayo,
briefing de exposicion y video_metadata.txt.