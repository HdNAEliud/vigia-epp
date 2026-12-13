PROYECTO.md — VigIA EPP (Unidad 4)
Actualizado: 2026-12-13 · Estado: U4 EN CURSO · Fase actual: cierre F4 + F5 · Bloque siguiente: F6
Commits de referencia: 1d8f4d1 (cierre 2.4) · 34e5d5d (F3-3.1) · 306e5dc (F3-3.2) · 91d62b6 (F3-3.3) · 350d9d0 (H20) · f3f54dc (H21) · 8cc026e (F3-3.4) · 0db2a56 (docs 3.4) · e8cc2ea (F3-3.5) · 672f040 (F3) · 487a518 (F4-4.1 v1) · d9bb527 (trio frontend f4b-1) · 38dfdd6 (docs evidencia F4) · [PENDIENTE: commit forense F5 + arquitectura]
Entrega final U4: semana del 14 de diciembre de 2026 [PENDIENTE: fecha y hora exactas]
SESION NUEVA / OTRA IA: lee este archivo COMPLETO antes de proponer o tocar nada.
No recetes fases cerradas. No inventes cifras, metricas, rutas ni resultados:
todo dato ausente se marca [PENDIENTE]. Documentos companeros obligatorios
(pidelos si no estan adjuntos): VigIA_EPP_Documento_Maestro.md,
Guia_Proyecto_Asignatura_VCyML.pdf, Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx,
U1A3.22ISC006.pdf, U2A3.22ISC006.pdf, U3A3.22ISC006.pdf.

Objetivo y origen
Proyecto de asignatura: Vision por Computadora y Machine Learning (INM-2508).
Institucion: Instituto Tecnologico Superior de Ebano, S.L.P.
Programa: Ingenieria en Sistemas Computacionales, 9. semestre. Aula B-12.
Docente: M.T.I. Jose Refugio Ruiz Garcia.
Proyecto: VigIA EPP — verificacion de Equipo de Proteccion Personal en obras de
construccion mediante vision por computadora. Analiza imagenes de camaras ya
instaladas y alerta cuando una persona no porta casco, chaleco reflejante o guantes.
Principio rector: apoya al personal de seguridad, no lo reemplaza. Sin biometria.
Integrantes: Eliud Aram Gamez Ramos (operador principal de sesiones: Takis),
Rosa Karina Orduna Puga, Lehidy Itzarely Ibarra Reyes.
No. de control para nombres de archivo: 22ISC006 [PENDIENTE: confirmar de quien].
Formato de entrega: UXA3.NoControl.pdf (sin espacios). Valor: 40% de la unidad,
minimo aprobatorio 28/40.

Entorno
SO: Windows 11. Editor: VS Code con el workspace ABIERTO EN vigia-epp
(NUNCA en la carpeta externa U4 Final: esa confusion ya costo un incidente en F0).
Raiz del repo (ruta absoluta, con espacios y bajo OneDrive):
C:\Users\marad\OneDrive\Desktop\9no Semestre\Machine Leearning - Cuco\Prácticas\U4 Final\vigia-epp
PowerShell 5.1: NO soporta &&. Usar ; o lineas separadas. Rutas con espacios
SIEMPRE entre comillas.
venv: .venv (Python 3.13.4). Activar: .venv\Scripts\Activate.ps1 (prompt (.venv)).
TensorFlow 2.21 CPU. En Windows nativo TF >= 2.11 NO usa GPU: el aviso
"TensorFlow GPU support is not available on native Windows" es esperado, no un error.
GPU local: NVIDIA GeForce RTX 4060 Laptop (8 GB VRAM) + Intel Core i7-13620H.
torch 2.14.1+cu126, CUDA True. Entrenar conectado a la corriente.
Produccion: onnxruntime 1.20.1, fastapi 0.115.6, uvicorn 0.34.0, pillow 11.1.0,
numpy 2.1.3, opencv-python-headless 5.1.0.95 (D13, pin corregido en H20). El
contenedor NO lleva TensorFlow (D5 extendida).
Entorno de entrenamiento fijado en requirements-dev.txt (torch, torchvision,
ultralytics 8.4.231, ipykernel, tf2onnx, onnx, opencv, pyyaml).
Notebooks: Jupyter dentro de VS Code. Colab queda solo como plan B (D10).
Nube: Render Web Service plan free, SIN metodo de pago (verificado en Billing).
0.1 CPU / 512 MB RAM. Duerme tras ~15 min sin trafico: despertar con una peticion
HTTP antes de capturas o pruebas. Health check de plataforma: GET /health cada 5 s.
Render inyecta PORT (observado: 10000); api/config.py lo respeta.
Repo: https://github.com/HdNAEliud/vigia-epp, rama main. Build de Render desde GitHub
con auto-deploy encendido (cada push a main dispara build; no hay boton que oprimir,
solo esperar live y verificar con el campo build de /health).
Dataset: Roboflow Universe "PPE Detection" (CC BY 4.0), formato YOLOv8, 5 clases en
orden: Gloves, Goggles, Hardhat, People, Safety Vest. Splits 1124/60/20 copiados en
data/ (ignorada por Git). Conteos verificados el 2026-12-09.
Video y foto propios (F5): capturados por el equipo con camara de telefono; edicion
de encuadre en editor de video gratuito (sin costo). ffmpeg NO esta instalado en el
equipo (ffprobe ausente): los metadatos de video se verifican con Shell.Application
o reproduccion en navegador, no con ffprobe.

Estado de fases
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
| F3-3.1 | /predict/frame, postproceso ONNX puro, paridad 121/121 vs 2.4c | CERRADA 2026-12-12 (34e5d5d) |
| F3-3.2 | /predict/scene con cnn_scene.onnx (D2), paridad TF-ONNX 9.83e-07 | CERRADA 2026-12-12 (306e5dc) |
| F3-3.3 | Tracker IoU + deque + histeresis k-de-n (D3), 14 a 1 alertas (92.9%) | CERRADA 2026-12-12 (91d62b6) |
| F3-3.4 | Pin de hilos ORT/OpenCV a 1 bajo cuota CFS; RSS de contenedor | CERRADA 2026-12-12 (8cc026e) |
| F3-3.5 | Sesiones con tracker + SQLite de incidencias (D6, RF4) | CERRADA 2026-12-12 (e8cc2ea) |
| F3 | Integracion API completa: frame, scene, tracker, histeresis, SQLite, redeploy | CERRADA 2026-12-12 (672f040, evidencia remota build f3-ses-1) |
| F4-4.1 | Vista foto (CU3), trio web f4b-1, stateless | EN CURSO (live; V1, V5@400px, V6, V7, T1 oscuro, T2 e integridad PASS con evidencia exportada; pendientes re-smoke V2/V3/V4 sobre f4b-1, V5 a 375 px exactos y T1 claro sobre f4b-1) |
| F4-4.2 | Video en vivo (CU1): getUserMedia + archivo de video + foto fija, session_id por corrida, alertas por flanco | IMPLEMENTADA y verificada parcialmente (W1, W2, W3 PASS; W4 PASS en letra, espiritu abierto por H27/H29; W5 y W6 pendientes) |
| F4-4.3 | Historico (CU2): tabla /incidencias, filtros, drawer con evidencia, CSV, ocultar+deshacer | IMPLEMENTADA y verificada parcialmente (X1 y X4 parciales con incidencia real id=3 y JSON crudo canonico; X2, X3, X5, X6 pendientes) |
| F4-4.4 | Polish: favicon inline, responsivo, plan B sin red | EN CURSO (favicon data-URI sin 404, responsivo a 400 px, cache localStorage de /health y veredicto; Y1 sin red pendiente; pulidos menores: pastilla trunca conteo a 400 px y overflow-wrap parte palabras en tabla de diagnostico) |
| F4 | Frontend web (foto, video en vivo, historico) | EN CURSO (criterio 5 respondido funcionalmente; cierre de verificacion pendiente) |
| F5 | Pruebas con datos y video reales + metricas | EN CURSO (C1, C2, C4, C5 PASS; C3 FAIL diagnosticado como H27; H28 y H29 documentados) |
| F6 | Reporte U4 + material + ensayo de demo | PENDIENTE |
Regla de oro conservada: se despliega antes de tener el modelo definitivo.
F1 aseguro el criterio 3; F3 lo reforzo con la API completa en la nube (build f3-ses-1).

Decisiones tecnicas firmadas
4.1 Heredadas de U1-U3 (NO se rediscuten)
Recall prioritario sobre precision para "sin EPP" (Doc. Maestro 3.3).
RF2: detectar por separado casco, chaleco y guantes. No etiqueta unica.
Plataforma web responsiva primero. Sin app movil nativa.
Formulacion multi-etiqueta: salida sigmoide, binary_crossentropy.
Sin identificacion biometrica (RNF4).
4.2 Unidad 4
D1 — Modelo final de dos etapas: YOLOv8n fine-tuneado sobre las anotaciones YOLO
del dataset (imgsz=640) + asociacion geometrica EPP->persona. Justificacion:
Tabla 1 de U3: mediana de alto de guante 28.25 px a 160 px vs 113.00 px a 640 px.
La deteccion a resolucion nativa resuelve por diseno el problema de resolucion.
D2 — La CNN de U3 NO se descarta: queda como clasificador de escena (/predict/scene)
y respaldo cuando no hay personas detectadas. Continuidad U1-U4 que premia la rubrica.
D3 — RNN: NO se integra LSTM/GRU en la arquitectura. Memoria temporal explicita en el
backend: tracker por IoU + buffer circular (deque, TDA justificado en U1) + histeresis
k-de-n cuadros. Tres argumentos: (a) no existen secuencias etiquetadas, una GRU no
tendria senal de supervision; (b) el parpadeo de un cuadro se resuelve a nivel de
aplicacion; (c) es auditable ante NOM-017-STPS-2001 ("3 de 5 cuadros" se explica,
una caja negra no). Se MEDIRA la reduccion de alertas por parpadeo con y sin
histeresis: la ficha U4 evalua la justificacion, no la presencia de la capa.
Medicion realizada en F3-3.3 y F3-3.5 (ver 6.6): 14 alertas crudas a 1 con
histeresis (92.9%); k-de-n cuenta violaciones en ventana, no consecutivas.
D4 — Un solo contenedor: FastAPI + Uvicorn sirve API REST y frontend estatico en el
mismo origen (sin CORS, una URL). Frontend HTML + JS vanilla. Camara en vivo con
getUserMedia + canvas. (Tailwind por CDN retirado: ver D17.)
D5 — YOLO en produccion con ONNX Runtime, no torch. Extension firmada en F2: la CNN de
U3 tambien viaja en ONNX (cnn_scene.onnx); el contenedor no incluye TensorFlow.
D6 — Incidencias (RF4) en SQLite dentro del contenedor. Limitacion documentada: el FS
de Render es efimero entre reinicios (confirmada empiricamente en F3 y reconfirmada
en F5: las incidencias id=1 y id=2 de corridas anteriores desaparecen tras swaps).
Firestore como opcional si el tiempo alcanza. No afirmar persistencia real sin
haberla implementado.
D7 — Reformulada: no hay min-instances que subir. El servicio free duerme tras ~15 min;
regla operativa: despertarlo con una peticion antes de capturas, pruebas o demo.
D8 — Historica: Hugging Face Spaces evaluado y descartado el 2026-12-09: su nivel
gratuito ya no ejecuta Docker ni Gradio (solo Static). Evidencia pendiente de copiar
a resultados_u4 (ver pendientes).
D9 — Plataforma final: Render Web Service free sin metodo de pago. Build desde GitHub,
runtime Docker, puerto por variable PORT. Plan B si hubiera exigido tarjeta:
PythonAnywhere free con adaptador WSGI (a2wsgi). No fue necesario.
D10 — Entrenamiento oficial de YOLOv8n: LOCAL en la RTX 4060 Laptop mediante Jupyter en
VS Code. Colab queda como plan B documentado y como ruta de reproduccion para
integrantes sin GPU. El notebook detecta el dispositivo automaticamente.
D11 — Localizador de personas (firmada 2026-12-12, motivada por H13): segunda etapa con
YOLOv8n COCO original exportado a ONNX estatico imgsz 320 (models/yolo_person.onnx),
filtrado a clase 0, conf 0.25, corre siempre. Evidencia 2.4a: recall de cobertura 11/12
valid y 3/3 test, latencia mediana 7.4 ms CPU, paridad H14 coords_rel 3.91e-06,
scores_abs 3.41e-06, funcional 3/3, delta RSS 22.6 MB remedido (H15).
D12 — Calibracion de umbrales por clase adelantada de F3 a 2.4c (firmada 2026-12-12):
seleccion SOLO sobre valid, max F1 objeto-level (IoU 0.5) sujeto a precision >= 0.85
(RNF2); empate mayor recall, luego menor conf. Resultado congelado: Gloves 0.20,
Goggles 0.20, Hardhat 0.35, Safety Vest 0.25; iou_nms 0.45; conf_persona 0.25.
Excepciones sin piso: Gloves y Goggles. Desviacion RNF2 documentada para guantes:
precision plana 0.714-0.769 en toda la rejilla, meta >85% inalcanzable con este
detector en cualquier umbral. Test evaluado una sola vez con umbrales congelados.
NO se mueven umbrales ante fallos de F5 (H27): el test ya se evaluo una vez.
D13 — Alineacion del preprocesamiento de produccion con cv2 (firmada 2026-12-12):
el letterbox de OnnxDetector usa cv2.resize INTER_LINEAR + cv2.copyMakeBorder
(BORDER_CONSTANT, 114) en lugar de PIL BILINEAR + np.pad. Motivacion: la
referencia 2.4c se computo con ultralytics (que usa cv2); con PIL, cinco imagenes
diagnosticadas presentaban personas marginales (volteos de confianza 0.05-0.10
alrededor de conf_persona=0.25) en ambas direcciones, causando 13 discrepancias
de conteo. Con cv2, 5/5 casos reproducen el CSV exacto sin mover ningun umbral
congelado en D12. opencv-python-headless==5.1.0.95 pineado en requirements.txt
(el 5.1.0 de tres componentes no existe en PyPI; corregido en H20).
D14 — Sistema visual del frontend (firmada 2026-12-12): azul institucional como color
primario y naranja de alta visibilidad como acento, con modo oscuro de tres estados
(auto/claro/oscuro) persistido en localStorage. El veredicto NO cambia: verde #16a34a y
rojo #dc2626 (contrato V2/V3, RNF5). El lienzo es independiente del tema porque las cajas
se dibujan sobre la fotografia. Contrastes medidos en la app: tema claro texto 17.85:1,
veredicto 3.30 (verde) y 4.83 (rojo); tema oscuro texto 14.40:1, veredicto 5.15 y 3.51.
Objetivos tactiles minimos 44 px.
D15 — Traduccion de etiquetas solo en presentacion (firmada 2026-12-12): Gloves->Guantes,
Goggles->Lentes de seguridad, Hardhat->Casco, People->Persona, Safety Vest->Chaleco
reflejante. El contrato de la API, los CSV de paridad, los umbrales D12 y las tablas del
reporte conservan la ontologia canonica del dataset. El nombre canonico queda accesible
en el atributo title y en el JSON crudo del drawer, para trazabilidad ante preguntas.
D16 — Contrato de version de frontend (firmada 2026-12-12): marcador f4b-1 declarado en
index.html (meta vigia-build), app.js (VERSION) y styles.css (cabecera), enlaces con
?v=f4b-1, vigia de arranque que hace visible el fallo si app.js no cargo, y criterio
"Integridad de archivos" en el autodiagnostico. Resuelve H26 sin depender de inspeccion
manual de consola.
D17 — Se retira Tailwind por CDN (amenda D4 en ese punto, firmada 2026-12-12): styles.css
resuelve layout y tema de forma autosuficiente. Motivos: elimina el warning de produccion
del Play CDN (consola limpia para V1), quita una dependencia de red de ~400 KB y habilita
el plan B sin red de 4.4. El nucleo de D4 se conserva: un solo contenedor FastAPI+Uvicorn,
mismo origen sin CORS, HTML+JS vanilla, camara con getUserMedia+canvas.
D18 — Estrategia de demostracion y material (firmada 2026-12-13): la demostracion en vivo
usa la camara de la laptop (CU1) como gancho, con laptop fija, buena luz y persona ocupando
70-80% del alto del cuadro (compensa H28 en webcam horizontal). Narrativa que trabaja CON
H27: entrada con casco y chaleco produce overlay "Falta Guantes" y UNA alerta (histeresis,
fallo hacia el lado seguro); quitarse el casco agrega "Casco" al rotulo en vivo (RF2 por
elemento); recolocarlo lo retira; se cierra con PPE-104 en Foto para el caso verde "Cumple"
con guantes detectados (dato de dataset) y con el Historico mostrando la incidencia y su
evidencia. El video vertical propio (1080x1440) queda como material de apoyo y evidencia
F5-C5. Los guantes en dato nuevo se presentan como limitacion H27 con sus numeros, no se
ocultan. Exposicion y guion: responsabilidad del equipo (Rosa Karina y Lehidy), no del
operador de sesiones.

Hallazgos documentados (material del reporte U4)
H1 — El SavedModel de U3 incluyo el bloque de aumento de datos (aumento_datos:
RandomFlip, RandomRotation, RandomZoom, RandomContrast, RandomBrightness) dentro del
grafo de servicio. En inferencia esas capas son identidad (verificado: diferencia
0.00e+00 original vs podado), pero tf2onnx no tiene equivalente ONNX para
StatelessRandomUniformV2 ni ImageProjectiveTransformV3 y el primer ONNX convertido
resulto INVALID_GRAPH. Correccion: poda del bloque, re-export del SavedModel de solo
inferencia y reconversion. Verificacion final: diferencia maxima TF vs ONNX 7.45e-06.
cnn_scene.onnx pesa 8.53 MB contra 20.80 MB del .keras.
H2 — TensorFlow 2.21 en Windows falla con FailedPreconditionError ("models is not a
directory") al crear directorios anidados con ruta relativa bajo OneDrive. Regla:
artefactos intermedios al temporal del SO con ruta absoluta; solo el ONNX final vive
en el repo.
H3 — Render inyecta PORT=10000; api/config.py lo lee con default 7860 solo para local.
H4 — El aviso de pip sobre sse-starlette fue sintoma de instalar fuera del venv
(Python global). Diagnosticado y corregido activando .venv antes de instalar.
H5 — Capas del modelo U3, en orden: imagen_entrada, aumento_datos, normalizacion,
mobilenetv2_1.00_160, gap, dropout_cabeza, presencia_epp. Entradas/salidas ONNX:
imagen_entrada -> output_0.
H6 — Evaluacion de nube con evidencia: GCP descartado por verificacion de pago en el
alta (captura guardada); HF Spaces descartado por Docker/Gradio de pago (captura en
chat, pendiente de guardar); Render confirmado sin metodo de pago. La narrativa de
costo cero del proyecto queda sostenida con evidencia en los tres frentes.
H7 — Kernel picker de VS Code vacio y aviso de interprete invalido: causa raiz ENOENT
de pet.exe (python-env-tools de ms-python.python 2026.10.0); el bin solo contenia
ThirdPartyNotices.txt (instalacion incompleta, sin evidencia de cuarentena: unica
deteccion de Defender del 27-nov sobre un zip ajeno al proyecto). Corregido con
reinstalacion limpia verificada (Test-Path de pet.exe True). Nota: la linea command
de pyvenv.cfg muestra mojibake "PrÃ¡cticas" por consola CP850 leyendo UTF-8;
cosmetico, sin efecto funcional.
H8 — pyyaml es dependencia transitiva de ultralytics y no estaba pineada en
requirements-dev.txt: ModuleNotFoundError 'yaml' con kernel correcto. Instalada 6.0.4
y pineada; reconciliados onnx 1.23.2 y tf2onnx 1.17.0 (usados en 2.2/2.3d). onnxslim
ausente deliberado: export con simplify=False para no instalar dependencias sin pin.
H9 — ultralytics 8.4.231 no autodescarga stems locales: load_checkpoint solo descarga
prefijos remotos; un nombre local ausente llega como FileNotFoundError hasta
torch.load. Descarga explicita con attempt_download_asset (descargador oficial de la
libreria).
H10 — El nombre canonico del activo COCO es yolov8n.pt; yolo8n.pt no existe en
GITHUB_ASSETS_NAMES ni en los activos del release v8.4.0, y attempt_download_asset
devuelve la ruta sin descargar para nombres desconocidos (fallo silencioso). El
nombre incorrecto se introdujo en la CONFIG de 2.3a y se corrigio con evidencia de la
lista de activos de la version instalada.
H11 — Desbalance de clases medido: Goggles 1 instancia en valid y 0 en test (no
evaluable); People debil en valid (P 0.289) frente a Safety Vest (P 0.878). Propiedad
del dataset, no fallo de entrenamiento; condiciona lectura de metricas y diseno de 2.4.
H12 — API de Metric en ultralytics: box.map50 y box.map son escalares (medias); los
arreglos por clase paralelos a ap_class_index son box.ap50 y box.ap (los que usa la
tabla por clase del propio validador). Indexarlos como arreglos produce IndexError.
H13 — People NO operativa en test: mAP50 0.008, mAP50-95 0.005; protocolo fijo TP 0/3
con 1 FP. La asociacion geometrica EPP->persona de D1 no puede depender de la clase
People del fine-tune. Resuelto con D11 (localizador COCO de segunda etapa).
H14 — Diferencia torch vs ORT de yolo_epp.onnx: absoluta global 1.02e-03, mayor que el
7.45e-06 de 2.2 porque la salida mezcla coordenadas en px (0-640) con confianzas
(0-1). Descomposicion: coords_rel max 1.78e-06, scores_abs max 1.40e-06, paridad
funcional 3/3. Desactivar optimizaciones de ORT NO reduce la diferencia (mismo orden,
direcciones mixtas): la causa es orden de acumulacion float32 de kernels CPU (oneDNN
torch vs MLAS ORT) con variabilidad entre corridas; la prediccion de reduccion no se
cumplio y se documenta. Aceptado bajo criterio preregistrado: scores_abs <=1e-4,
coords_rel <=1e-5, paridad True.
H15 — La medicion de RSS de 2.4a v1 reporto 0.0 MB: llamada Win32 GetProcessMemoryInfo
sin prototipos ctypes (pseudo-handle truncado a 32 bits) y BOOL de retorno no
chequeado; el criterio delta <=250 MB pasaba vacuamente. Corregido con prototipos
explicitos y remedido en kernel fresco: base 1081.9 MB, con 3 sesiones 1104.5 MB,
delta 22.6 MB (coherente con la suma en disco de los artefactos añadidos, 21.69 MB).
Los absolutos son cota superior del kernel de desarrollo (incluye torch/CUDA); el RSS
del contenedor en Render se midio en F3-3.4 (idle 73.8 / cargado 204.3 / delta 130.5
MB), cerrando H15 con numero de contenedor.
H16 — La concordancia GT v1 de 2.4c era invalida: el lado GT comparaba indice int contra
nombre str (ec == r), siempre falso, y gt_missing salia siempre las tres clases (2/14).
Corregida en v2 con mapeo indice->nombre: 6/14 pre-calibracion y 9/14 con D12. Causas
residuales declaradas: detector_miss (recuperado por D12), gt_parcial (cajas GT people
que excluyen EPP anotado, PPE-254 y PPE-672) y detector_fp no distinguible de omision
GT con este etiquetado.
H17 — Omision de anotacion de Safety Vest en un subconjunto de imagenes: personas con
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
misma omision de GT con este etiquetado; se reportan como no distinguibles. Nota F3-3.2:
la CNN de escena HEREDA la misma omision (PPE-12: Safety Vest 0.0198), evidencia de que
H17 es propiedad del dataset, no del modelo.
H18 — cv2.imread en Windows con rutas que contienen caracteres no ASCII (la "a"
acentuada de "Prácticas" bajo OneDrive) llega al decoder ANSI truncada
("Pr├ícticas" en el aviso de OpenCV) y devuelve None. No es reproducible en Linux
(Render). Mitigacion permanente: lectura por bytes + cv2.imdecode; nunca se usa
cv2.imread con ruta. Aplicada en diagnostico_resize.py y en
api/inference/onnx_runner.py::decode_bytes_to_bgr.
H19 — Paridad funcional del postproceso ONNX puro limitada por el interpolador de
redimensionado: PIL BILINEAR vs cv2 INTER_LINEAR generan diferencias sub-pixel en el
tensor de entrada que se propagan a las confianzas finales en ±0.05-0.10. Con PIL se
observan falsos positivos y negativos marginales (personas con confianza entre 0.25 y
0.35) en direcciones opuestas. La referencia 2.4c se computo con ultralytics (cv2), por
lo que el pipeline de produccion usa cv2 (D13) para reproducirla fielmente sin tocar los
umbrales congelados D12.
H20 — El pin de produccion de OpenCV se escribio con cv2.version (5.1.0, tres
componentes) en lugar de la version de distribucion de cuatro componentes.
opencv-python-headless==5.1.0 no existe en PyPI (404); la version valida es 5.1.0.95
con wheels cp37-abi3 manylinux x86_64 (compatibles cp313). Con el pin invalido el build
de Render fallo y el servicio conservo el deploy anterior (esqueleto F1): openapi.json
solo listaba /health y los POST a /predict/* respondian 405 desde el montaje
StaticFiles. Fallo silencioso desde fuera porque /health sigue 200 (VERSION_API
constante). Corregido a ==5.1.0.95 (commit 350d9d0); leccion: pinear por version de
distribucion (pip show), no por cv2.version.
H21 — El Dockerfile de F1 hacia COPY selectivo de api/ y web/ (escrito cuando no
existian modelos en el repo). Al integrar F3, /predict/frame y /predict/scene
respondian 500 en Render y 200 en local: la decodificacion cv2 pasaba y la carga de
sesiones ONNX fallaba por archivo inexistente. Los modelos si estaban en Git
(git ls-files models) y .dockerignore no excluia los .onnx; faltaba COPY models/.
Corregido agregando la linea (commit f3f54dc); leccion: copiar al contenedor el
inventario de artefactos que el codigo lee en runtime, no el esqueleto inicial.
H22 — En Render free (0.1 CPU, cuota CFS) los pools de hilos por defecto de ONNX
Runtime y OpenCV se sobre-suscriben y se throttlean en rafagas: /predict/frame en
regimen mediana 6698 ms, fuera de RNF1 (video <=2-3 s). Fix sin tocar modelos ni
umbrales: intra_op_num_threads=1, inter_op_num_threads=1,
session.intra_op.allow_spinning=0 y cv2.setNumThreads(1). Regimen pasa a mediana
1194 ms (rango 1098-1200), 5.6x mas rapido, cumple RNF1 (commit 8cc026e). Paridad
local preservada 121/121. Tradeoff: en local de 16 hilos un hilo es mas lento
(112.0 vs 68.7 ms mediana), aceptable. Leccion: bajo cuota CFS estrecha, un hilo por
sesion rinde mas que muchos hilos throttled.
H23 — Las pruebas contra un servicio con estado en memoria (tracker por sesion) deben
aislar sesiones por corrida (IDs unicos) o reiniciar el proceso entre corridas. La
bateria F3-3.5 v1 reuso session_ids fijos ("ses-sostenida" etc.) y una segunda corrida
contra el mismo uvicorn heredo t.confirmed=True y la ventana llena de la primera; el
flanco de subida no se disparo y C1 marco FAIL sin defecto en el codigo. Analo a H15
(criterio que pasaba vacuamente): aqui la prueba fallaba/pasaba por estado residual, no
por logica. Corregido con run_id UUID por corrida; el caso de frontera (3 violaciones
alternadas en ventana de 5) documenta ademas que k-de-n cuenta violaciones en ventana,
no consecutivas, significado literal de "3 de 5 cuadros" (D3).
H24 — BUILD_TAG es constante en api/config.py: un commit que solo toca web/ no lo cambia,
de modo que /health no distingue el deploy de frontend. Evidencia: build f3-ses-1 antes
(672f040) y despues (487a518) del push, mientras /app.js paso de inexistente en F1 a 200
con contenido de F4-4.1. Mitigacion adoptada (D16): marcador de version propio del
frontend mas criterio de integridad index/app/css, en lugar de subir el tag del backend.
El tag f3-ses-1 sigue siendo correcto porque el backend no cambio.
H25 — Comparar SHA256 crudo del archivo servido contra el working tree de Windows produce
un falso positivo de "deploy distinto". Evidencia: git ls-files --eol web/ devuelve
i/lf w/crlf en los tres archivos y core.autocrlf=true; los deltas de bytes contra el blob
en 487a518 son app.js 6187-6032=155, index.html 2903-2849=54, styles.css 1210-1186=24,
iguales al numero de saltos de linea de cada archivo. Causa: CRLF en el working tree
contra LF en el blob y en el contenedor Linux. Regla: verificar identidad por marcador de
contenido o normalizando EOL, nunca por hash crudo entre plataformas.
H26 — Reemplazo parcial de archivos: el deploy sirvio index.html nuevo con app.js y
styles.css viejos. Sintoma: TypeError "Cannot read properties of null (reading
addEventListener)" en app.js:155, porque el boton paso de id=analyze a id=btnAnalyze, y
pagina sin estilos. El fallo era silencioso para el operador (pagina en negro sin
explicacion). Correccion estructural (D16): ?v= en los enlaces, vigia de arranque con
mensaje visible, y criterio de integridad. Leccion: un frontend multi-archivo necesita un
contrato de version entre archivos y un modo de fallo visible, no solo disciplina de
pegado. Nota: el criterio V5 de objetivos tactiles detecto ademas 40 px en la primera
medicion (FAIL real, corregido a 44 px), evidencia de que la preregistracion no era vacua.
H27 — Desplazamiento de dominio en la clase Gloves sobre datos nuevos (F5, 2026-12-13).
Sobre 12 fotografias propias fuera del dataset, el veredicto no reporto guantes en 10 de
10 casos con guantes presentes (concordancia guantes 2/12, veredicto 8/12; F5-C3 FAIL).
Barrido forense de confianza (diagnostico_f5_guantes.py, sin tocar produccion): a conf
0.20 (umbral congelado D12) solo 2/12 encienden Gloves; a 0.10, 2/12; a 0.05, 6/12; a
0.01, 9/12. Descomposicion de los 10 fallos: (a) colapso de confianza fuera de
distribucion en ~5-6 imagenes, con cajas de guante geometricamente presentes pero conf
0.0536-0.0818, tres a cuatro veces bajo el umbral; (b) miss total en 3 imagenes (sin caja
a ninguna confianza); (c) un caso de asociacion (img_010): guante detectado a conf 0.3042
pero no asignado a la persona (unassigned_epp=1), por lo que el veredicto lo dio por
faltante pese a cruzar el umbral; (d) un falso positivo en mano desnuda (img_011, conf
0.3003) que la asociacion descarto, salvando el veredicto. La hipotesis de escala queda
descartada con medicion: altos de caja de guante a conf 0.05 entre 130.1 y 346.8 px
canonicos (65-173 px en el tensor 640), comparables o mayores que la mediana del dataset
(113 px, Tabla 1 U3); el fallo es de confianza de clase, no de localizacion ni de tamano.
Causa probable: apariencia de guante fuera de la distribucion del fine-tune (guante de
nitrilo azul marino con puno blanco, encuadre de cuerpo completo, luz de exterior).
Corroboracion: con las manos levantadas sosteniendo el casco (guantes grandes y contra
fondo contrastado) la clase SI cruza el umbral en cuadros de transicion del video (H29).
No se mueve ningun umbral D12 (congelados, test evaluado una sola vez) ni se modifica la
asociacion cerca de la entrega (riesgo de regresion sobre la paridad 121/121 de F3-3.1).
Mitigacion (aumentar o re-entrenar con guantes propios) fuera de alcance U4, mismo
tratamiento que H17. Regla operativa de demo (D18): para dato nuevo apoyarse en casco y
chaleco (9/12 y 10/12) y presentar guantes como limitacion conocida con estos numeros;
para guantes positivos usar imagenes del dataset (PPE-104/PPE-110, criterios V2/V3).
H28 — Degradacion de deteccion en la ruta de video por encuadre horizontal (F5,
2026-12-13). En la fuente "archivo de video" de 1280 px de ancho, el letterbox a 640
queda limitado por el ancho (r=0.5), de modo que una persona de ~646-674 px de alto en el
cuadro enviado llega a ~323-337 px en el tensor, contra ~548-623 px de las fotografias
verticales de F5 (personas de 1095-1246 px en marco 960x1280). Con esa escala reducida
mas la suavidad por cuadro del codec H.264, los cuadros base del video (persona con EPP
completo) se leyeron como no compliant: corrida horizontal 1 missing [Gloves] (coherente
con H27); corrida horizontal 2 missing [Gloves,Hardhat,Safety Vest]. Mitigacion validada:
re-encuadre vertical 1080x1440 en editor gratuito; en la corrida vertical la caja de
persona midio 1122 px en marco 960x1280 (~561 px en tensor), dentro del rango donde casco
y chaleco operan. Leccion: en video, el encuadre (fraccion del cuadro que ocupa la
persona) importa tanto como la resolucion del archivo; el letterbox limitado por el ancho
recorta a la mitad la resolucion efectiva en horizontal. No se mueven umbrales ni
asociacion.
H29 — Vacilacion de veredicto por cuadro en transiciones y con camara en mano (F5,
2026-12-13). En el video vertical (1080x1440, persona ~88% del alto del cuadro), los
veredictos por elemento variaron segun el momento: (a) manos en la cabeza sosteniendo el
casco: el casco queda fuera de la caja de persona y no se asigna (falta Hardhat correcto),
los brazos ocultan el frente del chaleco (falta Safety Vest) y los guantes levantados si
cruzan el umbral (presentes); (b) casco en el suelo y brazos abajo: veredicto coherente
[Hardhat, Gloves] con chaleco presente; (c) al recolocarse el casco con camara en mano:
veredicto [Gloves, Hardhat, Safety Vest] pese a casco puesto, por desenfoque de movimiento
y cambio de encuadre del pulso del operador. Los guantes a los costados no se detectan en
ningun segmento (H27). Conclusion: la ruta de video sirve para monitoreo y alertas, pero
los cuadros de transicion y los cuadros con camara en mano no son representativos del
estado real de EPP; para demostracion se requiere camara fija y segmentos quietos (D18).
El contraste parpadeo-contra-sostenido sigue respaldado por las baterias F3-3.3 y F3-3.5,
no por este video. La maquina de flanco e histeresis se comporto correctamente en todas
las corridas (una alerta por pista, pista estable, sin spam en 5 cuadros). No se mueven
umbrales D12 ni asociacion.

Inventario de artefactos
6.1 En el repo (Git)
API y despliegue: api/config.py (incluye BUILD_TAG para detectar live sin ambiguedad),
api/main.py (/health con build+rss_mb+active_sessions+incidents_total, /predict/frame,
/predict/scene, /incidencias, /incidencias/{id}/evidencia, montaje de estaticos),
api/inference/__init__.py, api/logic/__init__.py, api/store/__init__.py, api/__init__.py,
Dockerfile (con COPY models/), .dockerignore, requirements.txt (produccion, sin
TensorFlow, con opencv-python-headless==5.1.0.95), requirements-dev.txt (entrenamiento,
reconciliado con pyyaml/onnx/tf2onnx pineados), check_env.py, check_onnx.py,
export_cnn_onnx.py, PROYECTO.md, .gitkeep en docs/notebooks/training.
Inferencia: api/inference/onnx_runner.py (postproceso ONNX puro con cv2, decode
bytes->BGR, letterbox INTER_LINEAR, NMS por clase, pin de hilos H22),
api/inference/pipeline.py (dos etapas + asociacion, carga perezosa con candado),
api/inference/scene_classifier.py (cnn_scene.onnx NHWC, normalizacion en el grafo),
api/inference/sessions.py (tracker por session_id, tope 32, idle 600 s, encode_jpeg).
Logica: api/logic/association.py (funciones puras stdlib, 12/12 auto-pruebas),
api/logic/tracker.py (IoU voraz, deque, histeresis k-de-n, alerta por flanco, stdlib).
Store: api/store/incidents.py (SQLite portable tempfile + WAL, init/insert/list/
get/count, evidencia JPEG BLOB).
Pruebas y baterias: test_f3_parity.py (paridad 2.4c, criterios C1-C5),
test_f3_scene_parity.py (paridad TF-ONNX scene, C1-C3), test_f3_tracker.py (bateria
sintetica D3, C1-C6), test_f3_sessions.py (sesiones + SQLite, C1-C4 con run_id),
diagnostico_resize.py y diagnostico_personas.py (baterias forenses F3-3.1),
diagnostico_f5_guantes.py (barrido forense de confianza Gloves sobre canonicas F5, H27).
Modelos y contratos: models/config_despliegue.json, models/cnn_scene.onnx
(8,944,633 B, verificado), models/yolo_epp.onnx (12,750,257 B, verificado H14),
models/yolo_config.json (contrato de produccion, aceptado=True, umbrales D12),
models/yolo_person.onnx (12,698,162 B), models/person_config.json.
Frontend (f4b-1, en Git): web/index.html (marcado semantico, bootstrap de tema embebido
pre-paint, favicon inline data-URI, vigia de arranque), web/app.js (CU3 foto stateless con
imagen canonica <=1280 px JPEG q=0.9 compartida entre POST y overlay; CU1 video con
getUserMedia, archivo de video y foto fija, session_id unico por corrida, alertas por
flanco, latencia por cuadro; CU2 historico con busqueda, filtros, orden, seleccion
multiple, CSV, drawer con evidencia y ocultar+deshacer local; respaldo de escena D2 via
/predict/scene; autodiagnostico V1/V5/V6/V7/T1/T2 e integridad con exportacion JSON;
preferencias persistidas; sonido de alerta con mute visible), web/styles.css (sistema
visual D14, dos temas, barras de desplazamiento propias, objetivos tactiles 44 px,
movimiento reducido). Sin Tailwind CDN (D17).
Notebooks: training/train_yolo.ipynb (con salidas), training/person_stage.ipynb
(con salidas).
Evidencias: resultados_u4/evidencia_alta_gcp_requerimiento_pago.png,
resultados_u4/yolo_train_v1/ (args.yaml, results.csv, results.png),
resultados_u4/yolo_test_v1/ (per_class_test_conf05.csv, metrics_test.json,
confusion_matrix.png, BoxPR_curve.png), resultados_u4/person_stage_v1/metrics.json,
resultados_u4/association_v1/ (veredictos_personas.csv, veredictos_personas_d12.csv,
resumen.json, resumen_d12.json, concordancia_gt.json, concordancia_gt_d12.json,
calibracion_valid.json, descomposicion_veredictos.json, auditoria/ 10 overlays pre-D12,
auditoria_d12/ 10 overlays D12, diagnostico/ 4 overlays),
resultados_u4/f4_4_1/ (health_00/01/02.json, app_remoto_487a518_lf.js,
ppe110_remote.json, v6_stateless_control.json, evidencia_f4b1_400px.json;
[PENDIENTE: evidencia del build previo con FAIL de 40 px y capturas de V1-V4]),
resultados_u4/f5_reales/ (ground_truth.csv, resultados_f5.csv, canonical/ 12 jpg,
resp_*.json 12, forense_guantes.json; [PENDIENTE: video_metadata.txt]).
Documentacion: docs/arquitectura.md ([PENDIENTE de commitear]: endpoints con formatos de
solicitud/respuesta, recursos medidos, limitaciones D6/D7/H22/H17/RNF4, plan B de demo).
6.2 Fuera de Git (pesados o ignorados)
models/cnn_final.keras (21,813,905 B), data/train|valid|test + data.yaml (1124/60/20)
y sus labels.cache generados por ultralytics, models/saved_model_final/ (U3, origen de
la conversion ONNX). Corridas y pesos de YOLO (best.pt, last.pt, runs completos) en
C:\Users\marad\AppData\Local\Temp\vigia_yolo (H2). La BD local de incidencias vive en
%TEMP%\vigia_incidencias.db (portable, D6); en Render en /tmp/vigia_incidencias.db
(efimera). Originales de camara F5 y video: carpeta hermana
"..\Fotos - muestras" (13 jpg originales + video horizontal 62,859,406 B, SHA256
5252F60CC50A5A278D3B43DBF81A3E337612630232651A78848282139245EBC9, y el re-export
vertical 1080x1440 usado en la corrida F5-C5 [PENDIENTE: SHA256 y duracion del vertical]).
En Git solo quedan las versiones canonicas ligeras (6.1). "copiador de rutas
(ignorar).md": resuelto, fuera del indice y cubierto por .gitignore (38dfdd6).
6.3 Por generar
notebooks/U4A3_proyecto.ipynb (paralelo, espejo de baterias F5 y metricas, no resumen de
memoria); docs/U4A3.22ISC006.pdf (reporte final contra lista de cotejo); material de
apoyo y guion de demo (equipo); cierre de verificacion F4: re-smoke V2/V3/V4 sobre f4b-1,
V5 a 375 px exactos, T1 claro sobre f4b-1, W5, W6, X2-X6, Y1; commit de forense F5 y de
docs/arquitectura.md; video_metadata.txt; capturas de V1-V4 en resultados_u4/f4_4_1/.
Los endpoints /predict/frame, /predict/scene, /incidencias, el tracker por IoU, la
histeresis k-de-n y el SQLite de incidencias (F3) ya estan generados y verificados en
local y en la nube.
6.4 Nota de unidades
Los logs de ultralytics/TF reportan MiB etiquetados como MB; el inventario usa bytes
(cnn_scene 8,944,633 B = 8.53 MiB; yolo_epp 12,750,257 B = 12.16 MiB;
yolo_person 12,698,162 B = 12.11 MiB).
6.5 Metricas de referencia U3 (test, 20 imagenes, umbral 0.5)
Gloves P 1.0000 R 0.8333 F1 0.9091 (soporte 6) | Goggles F1 0.0000 (soporte 0, no
evaluable) | Hardhat P 0.7333 R 0.8462 F1 0.7857 (13) | People F1 0.0000 (2) |
Safety Vest P 0.8889 R 0.8000 F1 0.8421 (10). Micro: P 0.8276 R 0.7742 F1 0.8000.
Validacion post fine-tuning: val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018.
Latencia CPU lote=1: 92.8 ms; extremo a extremo 97.1 ms.
6.6 Metricas U4 acumuladas
Build Render clone-a-live: 36 s (2026-12-09). pip install en build: 13 s.
Diferencia TF vs ONNX (cnn_scene): 7.45e-06. Poda de aumento: 0.00e+00.
Entrenamiento YOLOv8n: 38/50 epocas, early stopping patience 10, mejor epoca 28,
fitness 0.3275, 5.7 min medidos, batch 16, imgsz 640, semilla 42, SGD lr0 0.01.
Validacion best.pt: P 0.5111 R 0.6283 mAP50 0.5414 mAP50-95 0.3046.
Test ultralytics (maximo F1 por clase): P 0.9337 R 0.5659 mAP50 0.6663 mAP50-95 0.3954.
Test protocolo fijo (conf 0.5, IoU 0.5, nivel objeto): micro P 0.7250 R 0.6591
F1 0.6905 (TP 29, FP 11, FN 15); macro F1 4 clases evaluables 0.5653; macro 5 clases
(Goggles=0, convencion U3) 0.4522 vs 0.5074 de U3. Por clase: Gloves 1.000/0.900/0.947
(10); Hardhat 0.579/0.733/0.647 (15); People 0.000/0.000/0.000 (3); Safety Vest
0.818/0.562/0.667 (16); Goggles n/a (0). Comparacion completa en celda 8 del notebook.
Verificacion ONNX YOLO: aceptado bajo criterio H14 (ver seccion 5).
Etapa persona (2.4a): recall cobertura 11/12 valid, 3/3 test; latencia 7.4 ms (320) y
28.2 ms (640); delta RSS 22.6 MB.
Asociacion (2.4c): 121 personas en 71/80 imagenes; cumplidas 4 con D12 vs composicion
GT con techo 1/15; descomposicion GT-matchable con D12: chaleco miss 0 y guantes miss 0
(antes 3 y 1); concordancia GT 9/14 con D12 (6/14 pre-calibracion); auditoria cruda
6/10, ajustada 10/10 (H17).
F3-3.1: paridad 121/121 (C1 conteo 121 personas y 9 imagenes en cero, C2 IoU >=0.99,
C3 veredicto exacto, C4 19 EPP no asignadas); latencia mediana en proceso 68.7 ms;
humo HTTP local PPE-104 con veredicto exacto, 291 ms primera llamada. cv2 headless
pineado (D13, pin corregido en H20).
F3-3.2: paridad TF vs ONNX mismo tensor 9.83e-07 (C1), cinco probabilidades en [0,1]
(C2), latencia mediana ORT 2.0 ms (C3). Observaciones: PPE-12 reproduce la omision H17
en la CNN de escena (Safety Vest 0.0198); PPE-110 diverge escena vs persona (limitacion
9.1.1 de U3), justifica D1 primaria y D2 respaldo.
F3-3.3 (D3): secuencia sintetica de 40 cuadros con parpadeo y bloque sostenido:
alertas crudas 14, con histeresis k=3/n=5 una sola (reduccion 92.9%). Una pista en 40
cuadros; confirmacion en cuadro 11 en secuencia mixta (el parpadeo del cuadro 7 sigue en
la ventana 7..11) y en cuadro 12 con ventana limpia (latencia k=3); expiracion de pista
tras 6 cuadros vacios (max_age=5); modulo solo stdlib. Incidente de expectativa: C3 v1
preregistrada en cuadro 12 omitio el parpadeo 7 dentro de la ventana; corregida con
derivacion explicita y control de ventana limpia, sin tocar el codigo.
F3-3.4 (H22, cierre H15): regimen remoto /predict/frame multi-hilo 6698 ms -> un hilo
mediana 1194 ms (1098-1200), 5.6x; primera llamada con carga 1997 ms. RSS contenedor
Render: idle 73.8 MB, cargado 204.3 MB, delta 130.5 MB, headroom 307.7 MB sobre 512.
H15 queda cerrado con numero de contenedor. Paridad local post-pin 121/121; mediana
local post-pin 112.0 ms.
F3-3.5 (D3, D6, RF4): medicion de histeresis sobre secuencias reales de dos imagenes del
dataset (PPE-104 compliant, PPE-110 no compliant, IoU entre cajas de persona ~0.75 =>
una sola pista, sin escision): sostenida 5 cuadros -> 1 alerta en frame 2; compliant 5
-> 0; parpadeo aislado (1 violacion en 5) -> 0; frontera (3 violaciones alternadas en 5)
-> 1 alerta en frame 4. SQLite: insert/list/get/count con evidencia JPEG (155073 bytes
en PPE-110). Persistencia local en %TEMP% (acumula ids entre corridas) vs efimera en
/tmp de Render (D6). RSS local con sesiones: sin explosion; tope 32 e idle 600 s en codigo.
Evidencia remota F3 (build f3-ses-1, commit 672f040): /health rss_mb=86.0 idle,
active_sessions e incidents_total operativos; /predict/frame con session_id 3 cuadros no
compliant -> 1 alerta frame 2 missing [Hardhat]; /incidencias 1 item;
/incidencias/{id}/evidencia 200 image/jpeg 155073 B; stateless PPE-104 veredicto exacto
(compliant true, Gloves/Hardhat/Safety Vest, alerts []); bbox remoto de persona PPE-110
[3.19,156.09,572.04,636.56] coincide con CSV [3.1893,156.0894,572.0444,636.5569]
redondeado (paridad de veredictos tambien en la nube). D6 confirmada empiricamente: la
incidencia id=1 de la corrida anterior desaparecio tras el swap de deploy (h0
incidents_total=0).
F4 frontend (f4b-1): evidencia exportada in-page en viewport 400 px (Edge 159, UA
Android Pixel 10): 14 criterios PASS, integridad index/app/css f4b-1/f4b-1/cargado, V1
consola 0 errores, V5 sin scroll 400<=400 y tactiles 44 px (tras FAIL de 40 px en el
build previo, corregido), T1 oscuro texto 14.40:1 y veredicto 5.15/3.51, V7 favicon
data-URI, T2 preferencias persistidas. V6 no vacuo reproducido tres veces con testigo de
RSS (191.5->195.7->196.6; 84.6->214.8->215.8; 79.8->209.2->210.4), deltas de sesiones e
incidencias +1/+1 y alerts [0,0,1] en las tres. V2/V3/V4 verificados sobre el build
487a518 (caja verde PPE-104 con present Gloves/Hardhat/Safety Vest; caja roja PPE-110
con missing Hardhat; frame 1.94 s primera llamada y 1.26 s regimen); re-smoke sobre
f4b-1 pendiente.
F5 datos nuevos (2026-12-13): 12 fotografias propias + 1 de dos personas + video, fuera
del dataset, con ground truth por observacion directa fijado ANTES de correr el modelo
(F5-C2 PASS) y consentimiento documentado del menor que aparece (uso academico, sin
biometria RNF4). Concordancia por elemento: casco 9/12 (recall donde presente 5/8,
especificidad donde ausente 4/4), chaleco 10/12 (8/10 y 2/2), guantes 2/12 (0/10 y 2/2),
veredicto 8/12; F5-C3 FAIL, diagnosticado como H27. Encuadre de seguridad: cero "cumple"
falsos en las doce; recall de "sin EPP" 8/8 = 1.000, precision 8/12 = 0.667 (el error
caro, el falso negativo, no ocurrio). Latencia foto en Render: 12/12 ok, primera llamada
2518 ms con carga de modelos, regimen n=11 mediana 1322 ms max 1508 ms (F5-C4 PASS,
reproduce los 1194 ms de F3-3.4 con payload mayor 960x1280). Video vertical 1080x1440
~60 s: 1 alerta (id=3) pista 0 cuadro 3, historico con evidencia y JSON crudo canonico
(F5-C5 PASS); W1 session unica por corrida PASS, W2 cuadros monotonos PASS, W3 1283 ms
PASS, W4 PASS en letra con espiritu abierto (H27/H29), W5/W6 pendientes.

Rubrica U4 (40 pts, minimo 28) y fase que la responde
| # | Criterio | Pts | Fase |
| --- | --- | --- | --- |
| 1 | Entrega puntual del proyecto completo | 2 | F6 |
| 2 | Modelo final integrado (+ RNN si aplica) | 4 | F2, F3 (cerradas: D1+D11+D12+D13 dos etapas; D3 memoria temporal explicita medida; D2 CNN integrada; sin LSTM/GRU justificado) |
| 3 | Modelo/API desplegado en la nube | 5 | F1, F3 (cerradas: API completa live build f3-ses-1) |
| 4 | Arquitectura de despliegue documentada | 3 | docs/arquitectura.md redactada, pendiente de commitear |
| 5 | Aplicacion web/movil funcional | 5 | F4 (implementada y live f4b-1; cierre de verificacion pendiente) |
| 6 | Probado con datos reales o nuevos | 3 | F5 (C1,C2,C4,C5 PASS; C3 FAIL documentado como H27 con causa y mitigacion futura) |
| 7 | Material de apoyo preparado | 3 | F6 (video vertical propio y foto de dos personas listos; guion del equipo) |
| 8 | Demostracion en vivo del sistema | 4 | F6 (D18: camara en vivo como gancho; plan B video y foto) |
| 9 | Expone con claridad el proyecto | 3 | F6 (equipo) |
| 10 | Responde con dominio a preguntas | 3 | F6 (H17/H27/H28/H29 y D3 son el material de dominio) |
| 11 | Trabajo en equipo consistente | 5 | transversal (roles U4 pendientes de definir) |

Reglas del agente
Tono academico objetivo. CERO emojis en reportes, documentacion y codigo.
Emojis permitidos solo en la conversacion de chat.
Espanol tecnico latinoamericano, sin relleno.
No inventar cifras: toda metrica sale de una ejecucion real o se marca [PENDIENTE].
No contradecir las decisiones firmadas de la seccion 4.
Codigo por bloques pequenos y autocontenidos: proposito, codigo, verificacion.
Se cierra con evidencia antes de abrir el siguiente bloque.
Reporte y notebook se construyen en paralelo al codigo, no al final.
PowerShell: ; no &&. Rutas con espacios entre comillas.
Verificar cwd con Get-Location antes de comandos con rutas relativas (cinco
incidentes: instalacion de pyyaml, tres listados de evidencia y activos F5 fuera del
repo). El terminal integrado puede abrir en training/ o en la carpeta hermana y no en
la raiz del repo; activar el venv no cambia el cwd.
Todo sub-bloque de notebook inicia con celda bootstrap autocontenida (rutas, imports,
carga de artefactos del repo); ningun sub-bloque depende de variables de kernels
anteriores (los reinicios son parte del protocolo de medicion, H15).
Artefactos intermedios al temporal del SO, nunca al repo (H2). Evidencia ligera y
reproducible SI va al repo (version canonicas exactas que vio el modelo, JSON, CSV);
originales pesados y video quedan fuera con ruta y SHA256 documentados.
Ante un error raro: bateria de reconocimiento (comandos de diagnostico) antes de
acumular fixes a ciegas.
Solo herramientas gratuitas o nivel gratuito. Nada de pago.
Al cerrar cada bloque o fase: actualizar seccion 3 y bitacora (seccion 11), y commit.
Al emitir handoff: PROYECTO.md regenerado completo y prompt de invocacion guardado
como archivo adjunto a la sesion nueva, junto con los documentos companeros.
Pruebas contra servicios con estado en memoria (tracker, sesiones): aislar sesiones
por corrida con IDs unicos (run_id) o reiniciar el proceso entre corridas; de lo
contrario el flanco de subida no se dispara y la prueba falla vacuamente por estado
residual (H23).
No medir durante el swap de deploy de Render: una peticion que cae entre el proceso
viejo y el nuevo muere con conexion cortada y Measure-Command reporta un numero
invalido (observado en F3-3.4/3.5). Confirmar el campo build de /health antes de
cronometrar; usar ok/ms por llamada para descartar lecturas invalidas.
Pinear dependencias por version de distribucion (pip show), no por el atributo de
version del nucleo (cv2.version), que puede tener menos componentes y no existir en
PyPI (H20).
Verificar el inventario de artefactos que el codigo lee en runtime contra el Dockerfile
antes de dar por bueno un deploy (H21): COPY selectivo de F1 dejo modelos fuera de la
imagen.
La identidad de un deploy de frontend se verifica por marcador de version y criterio de
integridad index/app/css, no por SHA256 crudo contra el working tree de Windows (H25) ni
por el BUILD_TAG del backend (H24). Al cambiar el frontend, subir el marcador ?v= en los
tres archivos en el mismo commit (H26).
La verificacion funcional se ejecuta in-page en la pestana Diagnostico y se exporta como
JSON. Sustituye a los snippets de consola, que fallaron tres veces: ruta de archivo
inexistente, copy() fuera del ambito de una continuacion async (Command Line API solo
existe en evaluacion sincrona de nivel superior), y ASI con un [ inicial que se
interpreto como indice de la expresion anterior.
Todo control accionable mide al menos 44 px de alto (V5). El criterio se preregistra
antes de medir y, si falla, se corrige el codigo, no el umbral.
Criterios de aceptacion se preregistran ANTES de ver los numeros; si un criterio falla,
se investiga con bateria forense, no se mueve el umbral a posteriori (H27: barrido de
confianza en vez de tocar D12).
Video de demostracion y material: encuadre vertical o persona ocupando >=70-80% del alto
del cuadro y camara fija (H28, H29); los cuadros de transicion y con camara en mano no
son representativos del estado real de EPP y no se usan como evidencia de veredicto.

Pendientes abiertos
[ ] Fecha y hora exactas de la entrega U4
[ ] Confirmar a quien corresponde el no. de control 22ISC006
[ ] Roles rotativos del equipo para U4 (en U3 lidero Rosa Karina; falta definir U4)
[ ] Logo institucional para portada del reporte
[ ] Copiar a resultados_u4 la captura del requerimiento PRO de Hugging Face (H6)
[ ] Decidir si Firestore entra en alcance (D6); por defecto NO y se documenta como
    trabajo futuro
[ ] Commitear diagnostico_f5_guantes.py, resultados_u4/f5_reales y docs/arquitectura.md
[ ] SHA256 y duracion del video vertical re-exportado; video_metadata.txt
[ ] Guardar en resultados_u4/f4_4_1 la evidencia del build previo con FAIL de 40 px y
    las capturas de V1-V4
[ ] Cierre de verificacion F4: re-smoke V2/V3/V4 sobre f4b-1, V5 a 375 px exactos,
    T1 claro sobre f4b-1, W5, W6, X2-X6, Y1 sin red
[ ] notebooks/U4A3_proyecto.ipynb paralelo y docs/U4A3.22ISC006.pdf
[ ] Guion de exposicion y ensayo cronometrado (equipo); plan B sin red para el aula
[ ] Mitigaciones H17/H27 (re-anotacion, detector externo, aumento con guantes propios):
    fuera de alcance U4; mencionar como trabajo futuro en el reporte

Roadmap detallado
F2-2.3 (CERRADA 2026-12-10, 10287e3) — training/train_yolo.ipynb: fine-tuning local
D10, 38 epocas, mejor 28; evaluacion test en dos protocolos y comparacion contra Tabla 4
de U3; export models/yolo_epp.onnx (opset 17, fp32, estatico) verificado (H14);
models/yolo_config.json como contrato de produccion.
F2-2.4 (CERRADA 2026-12-12, 1d8f4d1) — api/logic/association.py (funciones puras stdlib,
12/12 auto-pruebas); etapa persona D11 verificada; pipeline de dos etapas sobre 80
imagenes con veredictos por persona; calibracion D12 congelada en models/yolo_config.json;
auditoria visual y forense documentadas (H17).
F3 (CERRADA 2026-12-12, 672f040) — /predict/frame con postproceso ONNX puro y paridad
121/121 vs 2.4c (F3-3.1, D13); /predict/scene con cnn_scene.onnx (F3-3.2, D2); tracker
por IoU + deque + histeresis k-de-n con medicion 14->1 (F3-3.3, D3); pin de hilos bajo
cuota CFS y RSS de contenedor cerrando H15 (F3-3.4, H22); sesiones con tracker + SQLite
de incidencias (F3-3.5, D6/RF4); redeploy y evidencia remota build f3-ses-1. Hallazgos de
la fase: H18-H23.
F4 (EN CURSO) — Frontend f4b-1 live (d9bb527, 38dfdd6). 4.1 foto stateless con evidencia
exportada (14 criterios PASS a 400 px, V6 no vacuo x3); 4.2 video con tres fuentes
(camara, archivo, foto fija) y alertas por flanco, W1-W3 PASS y W4 en letra; 4.3
historico con drawer, evidencia y CSV, X1/X4 parciales; 4.4 favicon inline y cache
localStorage, Y1 pendiente. Cierre pendiente: re-smoke V2/V3/V4, V5@375, T1 claro,
W5, W6, X2-X6, Y1.
F5 (EN CURSO) — Datos nuevos propios: 12 fotos + foto de dos personas + video vertical
1080x1440. C1, C2, C4, C5 PASS; C3 FAIL documentado como H27 con barrido forense de
confianza y descomposicion de causas; H28 (escala de video horizontal, mitigada y
validada con re-encuadre vertical) y H29 (transiciones y camara en mano). Encuadre de
seguridad medido: recall de "sin EPP" 8/8, cero falsos "cumple".
F6 (PENDIENTE) — Reporte U4A3.22ISC006.pdf contra la lista de cotejo criterio por
criterio usando la estructura de U3A3 como plantilla; material de apoyo (video vertical,
foto de dos personas, capturas); demo en vivo segun D18; exposicion y preguntas a cargo
del equipo; plan B sin red y plan B de demo (video y foto) por si falla camara o internet
del aula.

Bitacora de sesiones
2026-12-09 | Qwen + Takis | F0 cerrada: estructura, .gitignore, venv, requirements
fijados, check_env confirma TF 2.21.0 y carga de cnn_final.keras (salida (None, 5)).
Incidente: check_env.py creado fuera del repo por workspace de VS Code en U4 Final;
corregido abriendo vigia-epp como workspace.
2026-12-09 | Qwen + Takis | D8/D9: GCP descartado por verificacion de pago (captura
guardada); HF Spaces descartado por Docker/Gradio de pago; Render confirmado sin metodo
de pago. F1 cerrada: https://vigia-epp.onrender.com live, build 36 s, /health 200 OK
desde PC y celular, PORT inyectado 10000.
2026-12-09 | Qwen + Takis | D10 firmada: entrenamiento local en RTX 4060 Laptop
(torch 2.14.1+cu126, CUDA True). Bloque 2.1 cerrado: dataset en data/ con conteos
1124/60/20. requirements-dev.txt generado.
2026-12-09 | Qwen + Takis | Bloque 2.2, intentos 1 y 2: hallazgo H1 (aumento de datos en
el grafo de servicio de U3 rompe tf2onnx) y H2 (FailedPreconditionError de TF bajo
OneDrive). Poda verificada con diferencia 0.00e+00; intermedio mudado al temporal.
2026-12-10 | Qwen + Takis | Bloque 2.2 CERRADO: cnn_scene.onnx de 8.53 MB, entrada
imagen_entrada (160,160,3), salida output_0 (5), diferencia maxima TF vs ONNX 7.45e-06.
Verificacion numerica OK.
2026-12-10 | Qwen + Takis | Handoff: PROYECTO.md regenerado completo y prompt de
invocacion emitido para continuar en sesion nueva a partir del bloque 2.3.
2026-12-10 | Qwen + Takis | Incidente de kernel diagnosticado con baterias 3-4: H7
(pet.exe ENOENT, reinstalacion limpia verificada). Nota CP850 en pyvenv.cfg.
2026-12-10 | Qwen + Takis | 2.3a CERRADA: pins y conteos 1124/60/20 OK. H8: pyyaml 6.0.4
instalada y pineada; primer incidente de cwd (terminal en training/).
2026-12-10 | Qwen + Takis | 2.3b CERRADA: H9 y H10 (descarga oficial yolov8n.pt v8.4.0);
38/50 epocas, mejor 28, fitness 0.3275, 5.7 min; evidencia curada en resultados_u4.
2026-12-10 | Qwen + Takis | 2.3c CERRADA: H12 y H13; test en dos protocolos y comparacion
contra Tabla 4 de U3 (celda 8); segundo incidente de cwd -> regla nueva en seccion 8.
2026-12-10 | Qwen + Takis | 2.3d CERRADA: export opset 17 fp32, H14 aceptado con criterio
preregistrado (coords_rel 1.78e-06, scores_abs 1.40e-06, paridad 3/3); yolo_config.json
con aceptado=True; requirements-dev.txt reconciliado (pyyaml 6.0.4, onnx 1.23.2,
tf2onnx 1.17.0; onnxslim ausente deliberado).
2026-12-12 | Qwen + Takis | Cierre administrativo de 2.3: celda de aceptacion H14 en
True, notebook guardado con salidas, PROYECTO.md regenerado con H7-H14 y reglas de cwd y
bootstrap, commit 10287e3 pushed, /health 200. D11-A firmada para 2.4.
2026-12-12 | Qwen + Takis | 2.4a CERRADA con H15 (RSS v1 roto, remedido 22.6 MB): recall
persona 11/12 y 3/3, latencia 7.4 ms, paridad H14 OK; yolo_person.onnx y
person_config.json en repo.
2026-12-12 | Qwen + Takis | 2.4b CERRADA: association.py 12/12 auto-pruebas por dos vias
de invocacion. Correcciones de celdas entregadas: desempaque GT en bateria 9 y filtro
People en barrido D12 (KeyError), anotadas sin hallazgo nuevo.
2026-12-12 | Qwen + Takis | 2.4c CERRADA y BLOQUE 2.4 CERRADO (commit 1d8f4d1): H16
(concordancia v1 invalida int-vs-str; v2 6/14 y 9/14), D12 congelada (Gloves 0.20,
Goggles 0.20, Hardhat 0.35, Safety Vest 0.25; excepciones Gloves/Goggles con desviacion
RNF2 documentada), H17 (omision GT de chaleco heredada por el detector; auditoria cruda
6/10 bajo umbral, ajustada 10/10 sin errores geometricos).
2026-12-12 | Qwen + Takis | Handoff: PROYECTO.md reformateado (secciones numeradas,
inventario corregido, bitacora depurada con hashes) y prompt de invocacion
PROMPT_INVOCACION_U4_F3.md emitido para sesion nueva en F3-3.1.
2026-12-12 | Qwen + Takis | F3-3.1 CERRADA (34e5d5d): api/inference/onnx_runner.py con
postproceso ONNX puro (decode bytes->BGR + letterbox cv2 + postprocess con NMS por
clase), api/inference/pipeline.py con carga perezosa, api/main.py con endpoint
/predict/frame JSON base64. Paridad vs resultados_u4/association_v1/veredictos_
personas_d12.csv: C1-C4 PASS 121/121, C5 latencia mediana 68.7 ms. H18 (cv2.imread rota
en rutas con acentos, mitigado con imdecode) y H19 (diferencia PIL vs cv2 en letterbox,
alineado en D13 con bateria A/B de 5 imagenes diagnosticadas que reproduce el CSV 5/5).
Contrato HTTP verificado sobre PPE-104 con veredicto exacto, 291 ms primera llamada.
2026-12-12 | Qwen + Takis | F3-3.2 CERRADA (306e5dc): api/inference/scene_classifier.py
(NHWC [1,160,160,3], normalizacion dentro del grafo H1/H5), endpoint /predict/scene en
api/main.py. C1 diff TF-ONNX 9.83e-07, C2 orden y rango PASS, C3 latencia mediana 2.0 ms.
Incidente de pegado cruzado (parche de funcion sobre el script de prueba) corregido con
reemplazo total de archivos. Observaciones PPE-12 (H17 heredada tambien por la CNN) y
PPE-110 (divergencia escena-persona, limitacion U3 9.1.1) registradas.
2026-12-12 | Qwen + Takis | F3-3.3 CERRADA (91d62b6): api/logic/tracker.py (IoU voraz
=0.3, deque maxlen=5, k=3, max_age=5, alerta por flanco de subida) y test_f3_tracker.py
C1-C6 PASS. Medicion D3: 14 alertas crudas a 1 con histeresis (92.9%). Incidente de
expectativa C3 (cuadro 12 vs 11) documentado con traza de ventanas y control limpio;
codigo sin cambios.
2026-12-12 | Qwen + Takis | H20 (350d9d0): pin opencv-python-headless==5.1.0 inexistente
en PyPI (404) provocaba build fallido en Render y deploy estancado en F1 (openapi solo
/health, POST 405 por StaticFiles). Evidencia PyPI: version valida 5.1.0.95 con wheels
abi3 manylinux x86_64. Corregido requirements.txt a ==5.1.0.95.
2026-12-12 | Qwen + Takis | H21 (f3f54dc): 500 remoto en /predict/* con build vivo y
rutas registradas; bateria Dockerfile/.dockerignore/git ls-files confirma modelos
ausentes de la imagen por COPY selectivo de F1. Fix: COPY models/ models/.
2026-12-12 | Qwen + Takis | F3-3.4 CERRADA (8cc026e, docs 0db2a56): pin de hilos ORT/
OpenCV a 1 (H22) lleva regimen remoto de 6698 a 1194 ms mediana (5.6x), cumple RNF1 en
free tier; paridad local 121/121 preservada. H15 cerrado con RSS de contenedor: idle
73.8 / cargado 204.3 / delta 130.5 MB, headroom 307.7. Build tag f3-perf-1 permite
detectar live sin ambiguedad. Medicion con manejo de fallo (ok/ms por llamada) descarta
lecturas invalidas de peticiones cortadas por swap de deploy.
2026-12-12 | Qwen + Takis | F3-3.5 CERRADA (e8cc2ea) y F3 CERRADA (docs 672f040):
api/inference/sessions.py (tracker por session_id, tope 32, idle 600 s, encode_jpeg para
evidencia), api/store/incidents.py (SQLite portable tempfile + WAL, init/insert/list/
get/count), /predict/frame con session_id opcional y alerts por flanco, /incidencias y
/incidencias/{id}/evidencia, /health con active_sessions e incidents_total. Bateria
test_f3_sessions.py C1-C4 PASS con run_id (H23): sostenida 1 alerta f2, compliant 0,
parpadeo aislado 0, frontera 1 alerta f4; evidencia JPEG 155073 B; stateless preservado.
Incidente H23 (estado residual entre corridas) documentado con rediseno de C1 y caso de
frontera que fija el significado de k-de-n. Nota D6: persistencia local vs efimera en
Render, ids acumulan en local.
2026-12-12 | Qwen + Takis | Evidencia remota F3 (build f3-ses-1, 672f040): /health
rss_mb=86.0 idle; /predict/frame con session_id 3 cuadros no compliant -> 1 alerta frame
2 missing [Hardhat]; /incidencias 1 item; evidencia 200 image/jpeg 155073 B; stateless
PPE-104 veredicto exacto; bbox remoto PPE-110 [3.19,156.09,572.04,636.56] coincide con
CSV redondeado (paridad tambien en nube). D6 confirmada empiricamente: incidencia id=1
de la corrida anterior desaparecio tras el swap (h0 incidents_total=0). Regla nueva en
seccion 8: no medir durante el swap de deploy.
2026-12-12 | Qwen + Takis | F4-4.1 ESPECIFICADO Y REDACTADO (NO aplicado): web/index.html
(reemplazar placeholder), web/app.js y web/styles.css (crear) con la especificacion de
seccion 10 (imagen canonica <=1280 px JPEG q=0.9, codigo de color, pastilla /health,
favicon inline, tabs con video/hist deshabilitados) y criterios V1-V5 preregistrados.
Pulido legitimo al re-emitir: eliminada linea redundante ctx.drawImage(view,0,0) en
drawBoxes (dibujaba el canvas sobre si mismo).
2026-12-12 | Qwen + Takis | CHECKPOINT FIN DE F3 / HANDOFF A F4: PROYECTO.md regenerado
completo; PROMPT_INVOCACION_U4_F4.md emitido. F3 queda cerrada con evidencia local y
remota; el unico criterio de la rubrica U4 sin responder de forma funcional es el 5.
2026-12-12 | Qwen + Takis | F4-4.1 aplicada y verificada parcialmente (487a518): trio web
commiteado y live. V1 PASS (consola sin errores, pastilla build f3-ses-1), V2 PASS
(PPE-104 caja verde, present Gloves/Hardhat/Safety Vest), V3 PASS (PPE-110 caja roja,
missing Hardhat), V4 PASS (frame 1.94 s primera llamada con carga, 1.26 s regimen), V7
PASS (sin 404 de favicon). H24 y H25 documentados con evidencia. POST de evidencia por
PowerShell fallo por nombre de archivo: el dataset usa nombres Roboflow con hash, no
PPE-104.jpg.
2026-12-12 | Qwen + Takis | V6 redisenado para no pasar vacuamente: la lectura de /health
posterior a los analisis coincidia con un contenedor reiniciado (RSS ~85 MB, BD efimera
D6), por lo que el invariante se reformulo sobre deltas con testigo de RSS y control
positivo con session_id unico. Tres corridas independientes: RSS 191.5->195.7->196.6,
84.6->214.8->215.8 y 79.8->209.2->210.4; las tres con alerts [0,0,1] y +1 incidencia/+1
sesion. Delta RSS 129.4 MB reproduce los 130.5 MB de F3-3.4.
2026-12-12 | Qwen + Takis | F4 ampliada a CU1, CU2 y autodiagnostico; D14 (tema
naranja/azul con modo oscuro), D15 (etiquetas en espanol solo en presentacion), D17
(retiro de Tailwind CDN). Incidente H26: index.html nuevo servido con app.js viejo
produjo TypeError en null y pagina sin estilos. Corregido con frontend autocontenido y
despues refactorizado al trio con contrato de version f4b-1 (D16): ?v=, vigia de arranque
y criterio de integridad. Evidencia exportada desde la app en viewport 400 px (Edge 159,
UA Android Pixel 10): 14 criterios PASS, integridad f4b-1/f4b-1/cargado, V5 tactiles
44 px (antes 40 FAIL), contraste oscuro texto 14.40:1 y veredicto 5.15/3.51. Commits
d9bb527 y 38dfdd6 pushed.
2026-12-13 | Qwen + Takis | F5 captura y medicion: 12 fotografias propias fuera del
dataset (4 completas, 4 sin casco, 2 sin chaleco, 2 sin guantes) mas foto de dos personas
(un adulto con EPP y un menor con chaleco amarillo-verde, consentimiento de la tutora
documentado) y video propio. Ground truth por observacion directa fijado antes de correr
el modelo (F5-C2). Bateria de medicion con preprocesamiento canonico y normalizacion
EXIF: concordancia casco 9/12, chaleco 10/12, guantes 2/12, veredicto 8/12 (F5-C3 FAIL);
latencia 12/12 ok, primera 2518 ms con carga, regimen mediana 1322 ms max 1508 ms
(F5-C4 PASS). EXIF descartado como causa (orient=1 en las doce). Forense
diagnostico_f5_guantes.py: conf 0.20 2/12, 0.10 2/12, 0.05 6/12, 0.01 9/12; altos de caja
de guante 130.1-346.8 px canonicos (escala descartada); descomposicion en colapso de
confianza, miss total, un caso de asociacion (img_010 conf 0.3042 no asignado) y un falso
positivo contenido (img_011 conf 0.3003). H27 firmado. Encuadre de seguridad: cero
"cumple" falsos, recall de "sin EPP" 8/8.
2026-12-13 | Qwen + Takis | F5 video: la fuente horizontal 1280 px degrado la deteccion
(persona ~323-337 px en tensor) y los cuadros base se leyeron no compliant (H28);
re-encuadre vertical 1080x1440 en editor gratuito valido la mitigacion (caja de persona
1122 px en marco 960x1280, ~561 px en tensor). Corrida vertical: 1 alerta id=3 pista 0
cuadro 3, historico con evidencia y JSON crudo canonico (F5-C5 PASS); W1-W3 PASS, W4 PASS
en letra con espiritu abierto. H29 firmado: transiciones con casco en mano fuera de la
caja de persona, oclusion de chaleco por brazos y desenfoque por camara en mano producen
veredictos vacilantes no representativos. D18 firmada: demo en vivo con camara de laptop
como gancho y narrativa que trabaja con H27; exposicion y guion a cargo del equipo.
2026-12-13 | Qwen + Takis | CHECKPOINT FIN DE F4-F5 / HANDOFF A F6: PROYECTO.md
regenerado completo (H28-H29, D18, metricas F5 en 6.6, inventario f5_reales, pendientes
depurados) y PROMPT_INVOCACION_U4_F6.md emitido. Quedan por cerrar: verificacion fina de
F4 (re-smoke V2/V3/V4, V5@375, T1 claro, W5, W6, X2-X6, Y1), commits de forense F5 y
arquitectura.md, notebook paralelo y reporte F6.