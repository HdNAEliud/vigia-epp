PROYECTO.md — VigIA EPP (Unidad 4)
Actualizado: 2026-12-12 · Estado: U4 EN CURSO · Fase actual: F2 · Bloque actual: 2.4 (por abrir; requiere D11)
Entrega final U4: semana del 14 de diciembre de 2026 [PENDIENTE: fecha y hora exactas]
SESION NUEVA / OTRA IA: lee este archivo COMPLETO antes de proponer o tocar nada.
No recetes fases cerradas. No inventes cifras, metricas, rutas ni resultados:
todo dato ausente se marca [PENDIENTE]. Documentos companeros obligatorios
(pidelos si no estan adjuntos): VigIA_EPP_Documento_Maestro.md,
Guia_Proyecto_Asignatura_VCyML.pdf, Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx,
U1A3.22ISC006.pdf, U2A3.22ISC006.pdf, U3A3.22ISC006.pdf.
1. Objetivo y origen
Proyecto de asignatura: Vision por Computadora y Machine Learning (INM-2508).
Institucion: Instituto Tecnologico Superior de Ebano, S.L.P.
Programa: Ingenieria en Sistemas Computacionales, 9. semestre. Aula B-12.
Docente: M.T.I. Jose Refugio Ruiz Garcia.
Proyecto: VigIA EPP — verificacion de Equipo de Proteccion Personal en obras de
construccion mediante vision por computadora. Analiza imagenes de camaras ya
instaladas y alerta cuando una persona no porta casco, chaleco reflejante o guantes.
Principio rector: apoya al personal de seguridad, no lo reemplaza. Sin biometria.
Integrantes:
Eliud Aram Gamez Ramos (operador principal de sesiones: Takis)
Rosa Karina Orduna Puga
Lehidy Itzarely Ibarra Reyes
No. de control para nombres de archivo: 22ISC006 [PENDIENTE: confirmar de quien]
Formato de entrega: UXA3.NoControl.pdf (sin espacios). Valor: 40% de la unidad,
minimo aprobatorio 28/40.
2. Entorno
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
numpy 2.1.3. El contenedor NO lleva TensorFlow (D5 extendida).
Entorno de entrenamiento fijado en requirements-dev.txt (torch, torchvision,
ultralytics 8.4.231, ipykernel, tf2onnx, onnx, opencv, pyyaml).
Notebooks: Jupyter dentro de VS Code. Colab queda solo como plan B (D10).
Nube: Render Web Service plan free, SIN metodo de pago (verificado en Billing).
0.1 CPU / 512 MB RAM. Duerme tras ~15 min sin trafico: despertar con una peticion
HTTP antes de capturas o pruebas. Health check de plataforma: GET /health cada 5 s.
Render inyecta PORT (observado: 10000); api/config.py lo respeta.
Repo: https://github.com/HdNAEliud/vigia-epp, rama main. Build de Render desde GitHub.
Dataset: Roboflow Universe "PPE Detection" (CC BY 4.0), formato YOLOv8, 5 clases en
orden: Gloves, Goggles, Hardhat, People, Safety Vest. Splits 1124/60/20 copiados en
data/ (ignorada por Git). Conteos verificados el 2026-12-09.
3. Estado de fases
| Fase|Contenido|Estado|
| ---|---|---|
| U1|Planeacion, requisitos, dataset, TDA, roles|CERRADA (entregada 2026-09-10)|
| U2|Baseline MLP + comparacion de nube|CERRADA (entregada 2026-10-15)|
| U3|CNN MobileNetV2 + fine-tuning + comparacion|CERRADA (entregada 2026-11-12)|
| F0|PROYECTO.md, estructura, entorno, check_env|CERRADA 2026-12-09|
| F1|API minima + Docker + deploy Render|CERRADA 2026-12-09|
| F2-2.1|Dataset en data/ con conteos verificados|CERRADA 2026-12-09|
| F2-2.2|CNN de U3 a ONNX podada y verificada|CERRADA 2026-12-10|
| F2-2.3|Notebook de entrenamiento YOLOv8n local|CERRADA 2026-12-10|
| F2-2.4|Logica de asociacion EPP-persona con pruebas|PENDIENTE (siguiente; requiere D11 por H13)|
| F3|Integracion API: /predict/frame, tracker, histeresis, SQLite|PENDIENTE|
| F4|Frontend web (foto, video en vivo, historico)|PENDIENTE|
| F5|Pruebas con datos y video reales + metricas|PENDIENTE|
| F6|Reporte U4 + material + ensayo de demo|PENDIENTE|
Regla de oro conservada: se despliega antes de tener el modelo definitivo.
F1 ya aseguro el criterio 3 de la rubrica con el esqueleto en linea.
4. Decisiones tecnicas firmadas
Heredadas de U1-U3 (NO se rediscuten)
Recall prioritario sobre precision para "sin EPP" (Doc. Maestro 3.3).
RF2: detectar por separado casco, chaleco y guantes. No etiqueta unica.
Plataforma web responsiva primero. Sin app movil nativa.
Formulacion multi-etiqueta: salida sigmoide, binary_crossentropy.
Sin identificacion biometrica (RNF4).
Unidad 4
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
D4 — Un solo contenedor: FastAPI + Uvicorn sirve API REST y frontend estatico en el
mismo origen (sin CORS, una URL). Frontend HTML + JS vanilla + Tailwind por CDN.
Camara en vivo con getUserMedia + canvas.
D5 — YOLO en produccion con ONNX Runtime, no torch. Extension firmada en F2: la CNN de
U3 tambien viaja en ONNX (cnn_scene.onnx); el contenedor no incluye TensorFlow.
D6 — Incidencias (RF4) en SQLite dentro del contenedor. Limitacion documentada: el FS
de Render es efimero entre reinicios. Firestore como opcional si el tiempo alcanza.
No afirmar persistencia real sin haberla implementado.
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
5. Hallazgos documentados (material del reporte U4)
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
People del fine-tune. Decision D11 (localizador de personas) se firma al abrir 2.4.
H14 — Diferencia torch vs ORT de yolo_epp.onnx: absoluta global 1.02e-03, mayor que el
7.45e-06 de 2.2 porque la salida mezcla coordenadas en px (0-640) con confianzas
(0-1). Descomposicion: coords_rel max 1.78e-06, scores_abs max 1.40e-06, paridad
funcional 3/3. Desactivar optimizaciones de ORT NO reduce la diferencia (mismo orden,
direcciones mixtas): la causa es orden de acumulacion float32 de kernels CPU (oneDNN
torch vs MLAS ORT) con variabilidad entre corridas; la prediccion de reduccion no se
cumplio y se documenta. Aceptado bajo criterio preregistrado: scores_abs<=1e-4,
coords_rel<=1e-5, paridad True.
6. Inventario de artefactos
En el repo (Git)
api/config.py, api/main.py (/health + montaje de estaticos), api/inference|logic|store
(paquetes vacios esperando F3), web/index.html (placeholder), Dockerfile, .dockerignore,
requirements.txt (produccion, sin TensorFlow), requirements-dev.txt (entrenamiento,
reconciliado con pyyaml/onnx/tf2onnx pineados), check_env.py, check_onnx.py,
export_cnn_onnx.py, models/config_despliegue.json, models/cnn_scene.onnx (8.53 MB,
verificado), models/yolo_epp.onnx (12,750,257 B, verificado H14), models/yolo_config.json
(contrato de produccion con aceptado=True), training/train_yolo.ipynb (con salidas),
resultados_u4/yolo_train_v1/ (args.yaml, results.csv, results.png),
resultados_u4/yolo_test_v1/ (per_class_test_conf05.csv, metrics_test.json,
confusion_matrix.png, BoxPR_curve.png), PROYECTO.md, .gitkeep en docs/notebooks/training,
resultados_u4/evidencia_alta_gcp_requerimiento_pago.png.
Fuera de Git (pesados o ignorados)
models/cnn_final.keras (20.80 MB), data/train|valid|test + data.yaml (1124/60/20) y sus
labels.cache generados por ultralytics, models/saved_model_final/ (U3, origen de la
conversion ONNX). Corridas y pesos de YOLO (best.pt, last.pt, runs completos) en
C:\Users\marad\AppData\Local\Temp\vigia_yolo (H2).
Por generar
api/logic/association.py (F2-2.4), endpoints /predict/scene y /predict/frame (F3),
web/app.js y web/styles.css y favicon (F4), docs/arquitectura.md (F1-F6),
notebooks/U4A3_proyecto.ipynb (paralelo), resultados_u4/* (evidencias restantes),
docs/U4A3.22ISC006.pdf (reporte final).
Nota de unidades: los logs de ultralytics/TF reportan MiB etiquetados como MB; el
inventario usa bytes (cnn_scene 8,944,633 B = 8.53 MiB; yolo_epp 12,750,257 B = 12.16 MiB).
Metricas de referencia U3 (test, 20 imagenes, umbral 0.5)
Gloves P 1.0000 R 0.8333 F1 0.9091 (soporte 6) | Goggles F1 0.0000 (soporte 0, no
evaluable) | Hardhat P 0.7333 R 0.8462 F1 0.7857 (13) | People F1 0.0000 (2) |
Safety Vest P 0.8889 R 0.8000 F1 0.8421 (10). Micro: P 0.8276 R 0.7742 F1 0.8000.
Validacion post fine-tuning: val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018.
Latencia CPU lote=1: 92.8 ms; extremo a extremo 97.1 ms.
Metricas U4 acumuladas
Build Render clone-a-live: 36 s (2026-12-09). pip install en build: 13 s.
Diferencia TF vs ONNX (cnn_scene): 7.45e-06. Poda de aumento: 0.00e+00.
Entrenamiento YOLOv8n: 38/50 epocas, early stopping patience 10, mejor epoca 28,
fitness 0.3275, 5.7 min medidos, batch 16, imgsz 640, semilla 42, SGD lr0 0.01.
Validacion best.pt: P 0.5111 R 0.6283 mAP50 0.5414 mAP50-95 0.3046.
Test ultralytics (maximo F1 por clase): P 0.9337 R 0.5659 mAP50 0.6663 mAP50-95 0.3954.
Test protocolo fijo (conf 0.5, IoU 0.5, nivel objeto): micro P 0.7250 R 0.6591 F1 0.6905
(TP 29, FP 11, FN 15); macro F1 4 clases evaluables 0.5653; macro 5 clases (Goggles=0,
convencion U3) 0.4522 vs 0.5074 de U3. Por clase: Gloves 1.000/0.900/0.947 (10);
Hardhat 0.579/0.733/0.647 (15); People 0.000/0.000/0.000 (3); Safety Vest
0.818/0.562/0.667 (16); Goggles n/a (0). Comparacion completa en celda 8 del notebook.
Verificacion ONNX YOLO: aceptado bajo criterio H14 (ver seccion 5).
7. Rubrica U4 (40 pts, minimo 28) y fase que la responde
| #|Criterio|Pts|Fase|
| ---|---|---|---|
| 1|Entrega puntual del proyecto completo|2|F6|
| 2|Modelo final integrado (+ RNN si aplica)|4|F2, F3|
| 3|Modelo/API desplegado en la nube|5|F1 (cerrado)|
| 4|Arquitectura de despliegue documentada|3|F1, F6|
| 5|Aplicacion web/movil funcional|5|F4|
| 6|Probado con datos reales o nuevos|3|F5|
| 7|Material de apoyo preparado|3|F6|
| 8|Demostracion en vivo del sistema|4|F6|
| 9|Expone con claridad el proyecto|3|F6|
| 10|Responde con dominio a preguntas|3|F6|
| 11|Trabajo en equipo consistente|5|transversal|
8. Reglas del agente
Tono academico objetivo. CERO emojis en reportes, documentacion y codigo.
Emojis permitidos solo en la conversacion de chat.
Espanol tecnico latinoamericano, sin relleno.
No inventar cifras: toda metrica sale de una ejecucion real o se marca [PENDIENTE].
No contradecir las decisiones firmadas de la seccion 4.
Codigo por bloques pequenos y autocontenidos: proposito, codigo, verificacion.
Se cierra con evidencia antes de abrir el siguiente bloque.
Reporte y notebook se construyen en paralelo al codigo, no al final.
PowerShell: ; no &&. Rutas con espacios entre comillas.
Antes de comandos con rutas relativas en PowerShell: verificar cwd con Get-Location.
El terminal integrado puede abrir en training/ y no en la raiz del repo (dos
incidentes: instalacion de pyyaml y listados de evidencia). Activar el venv no cambia
el cwd.
Artefactos intermedios al temporal del SO, nunca al repo (H2).
Ante un error raro: bateria de reconocimiento (comandos de diagnostico) antes de
acumular fixes a ciegas.
Solo herramientas gratuitas o nivel gratuito. Nada de pago.
Al cerrar cada bloque o fase: actualizar seccion 3 y bitacora (seccion 11), y commit.
9. Pendientes abiertos
[ ] Fecha y hora exactas de la entrega U4
[ ] Confirmar a quien corresponde el no. de control 22ISC006
[ ] Copiar a resultados_u4 la captura del requerimiento PRO de Hugging Face (H6)
[ ] Roles rotativos del equipo para U4 (en U3 lidero Rosa Karina; falta definir U4)
[ ] Logo institucional para portada del reporte
[ ] Fuente y licencia de video real de obra para F5
[ ] favicon para el frontend (404 observado en logs de Render desde F1)
[ ] Decidir si Firestore entra en alcance (D6)
[ ] D11: localizador de personas para la asociacion EPP-persona (H13); se firma al abrir 2.4
10. Roadmap detallado
F2-2.3 (CERRADA 2026-12-10) — training/train_yolo.ipynb: fine-tuning local D10, 38
epocas, mejor 28; evaluacion test en dos protocolos y comparacion contra Tabla 4 de
U3; export models/yolo_epp.onnx (opset 17, fp32, estatico) verificado (H14) +
models/yolo_config.json como contrato de produccion con umbrales provisionales
(conf_epp 0.5, conf_persona 0.25, iou_nms 0.45; calibracion diferida a F3 sobre
validacion).
F2-2.4 (SIGUIENTE) — api/logic/association.py: IoU, contencion de cajas, asociacion
EPP->persona, veredicto por persona contra RF2. Prerrequisito: firmar D11 (localizador
de personas) por H13 antes de escribir logica. Auto-pruebas con casos construidos.
F3 — /predict/frame (deteccion por persona + veredictos), /predict/scene con
cnn_scene.onnx, tracker por IoU, deque + histeresis k-de-n, SQLite de incidencias,
medicion del efecto de la histeresis (evidencia de D3). Redeploy en Render.
F4 — Frontend: vista foto (CU3), video en vivo (CU1), historico (CU2), responsivo,
alertas por color, favicon.
F5 — Imagenes nuevas fuera del dataset + video real de obra; latencia extremo a
extremo medida en Render; tabla de resultados para el reporte.
F6 — Reporte U4A3.22ISC006.pdf contra la lista de cotejo criterio por criterio,
material de apoyo, guion de demo, ensayo cronometrado, plan B sin red.
11. Bitacora de sesiones
2026-12-09 | Qwen + Takis | F0 cerrada: estructura, .gitignore, venv, requirements
fijados, check_env confirma TF 2.21.0 y carga de cnn_final.keras (salida (None, 5)).
Incidente: check_env.py creado fuera del repo por workspace de VS Code en U4 Final;
corregido abriendo vigia-epp como workspace.
2026-12-09 | Qwen + Takis | D8/D9: GCP descartado por verificacion de pago (captura
guardada); HF Spaces descartado por Docker/Gradio de pago; Render confirmado sin
metodo de pago. F1 cerrada: https://vigia-epp.onrender.com live, build 36 s,
/health 200 OK desde PC y celular, PORT inyectado 10000.
2026-12-09 | Qwen + Takis | D10 firmada: entrenamiento local en RTX 4060 Laptop
(torch 2.14.1+cu126, CUDA True). Bloque 2.1 cerrado: dataset en data/ con conteos
1124/60/20. requirements-dev.txt generado.
2026-12-09 | Qwen + Takis | Bloque 2.2, intentos 1 y 2: hallazgo H1 (aumento de datos
en el grafo de servicio de U3 rompe tf2onnx) y H2 (FailedPreconditionError de TF bajo
OneDrive). Poda verificada con diferencia 0.00e+00; intermedio mudado al temporal.
2026-12-10 | Qwen + Takis | Bloque 2.2 CERRADO: cnn_scene.onnx de 8.53 MB, entrada
imagen_entrada (160,160,3), salida output_0 (5), diferencia maxima TF vs ONNX
7.45e-06. Verificacion numerica OK.
2026-12-10 | Qwen + Takis | Handoff: PROYECTO.md regenerado completo y prompt de
invocacion emitido para continuar en sesion nueva a partir del bloque 2.3.
2026-12-10 | Qwen + Takis | Incidente de kernel diagnosticado con baterias 3-4: H7
(pet.exe ENOENT, reinstalacion limpia verificada). Nota CP850 en pyvenv.cfg.
2026-12-10 | Qwen + Takis | 2.3a CERRADA: pins y conteos 1124/60/20 OK. H8: pyyaml
6.0.4 instalada y pineada; primer incidente de cwd (terminal en training/).
2026-12-10 | Qwen + Takis | 2.3b CERRADA: H9 y H10 (descarga oficial yolov8n.pt
v8.4.0); 38/50 epocas, mejor 28, fitness 0.3275, 5.7 min; evidencia curada en
resultados_u4.
2026-12-10 | Qwen + Takis | 2.3c CERRADA: H12 y H13; test en dos protocolos y
comparacion contra Tabla 4 de U3 (celda 8); segundo incidente de cwd -> regla nueva
en seccion 8.
2026-12-10 | Qwen + Takis | 2.3d CERRADA: export opset 17 fp32, H14 aceptado con
criterio preregistrado (coords_rel 1.78e-06, scores_abs 1.40e-06, paridad 3/3);
yolo_config.json con aceptado=True; requirements-dev.txt reconciliado (pyyaml 6.0.4,
onnx 1.23.2, tf2onnx 1.17.0; onnxslim ausente deliberado).
2026-12-12 | Qwen + Takis | Cierre administrativo de 2.3: celda de aceptacion H14 en
True, notebook guardado con salidas, PROYECTO.md regenerado con H7-H14 y regla de
cwd, commit del bloque. Siguiente: 2.4, prerequisito D11 por H13.