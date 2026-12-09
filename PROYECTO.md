# PROYECTO.md — VigIA EPP

Actualizado: 2026-12-09 · Estado: U4 EN CURSO · Fase actual: F0 (entorno y estructura)
Entrega final U4: semana del 14 de diciembre de 2026 [PENDIENTE: fecha y hora exactas]

SESION NUEVA / OTRA IA: lee esto COMPLETO antes de tocar nada. No recetes fases cerradas.
No inventes cifras, metricas, rutas ni resultados. Todo dato ausente se marca [PENDIENTE].

---

## 1. Objetivo y origen

Proyecto de asignatura: Vision por Computadora y Machine Learning (INM-2508).
Institucion: Instituto Tecnologico Superior de Ebano, S.L.P.
Programa: Ingenieria en Sistemas Computacionales, 9. semestre. Aula B-12.
Docente: M.T.I. Jose Refugio Ruiz Garcia.

Proyecto: VigIA EPP — verificacion de Equipo de Proteccion Personal en obras de
construccion mediante vision por computadora. Analiza imagenes de camaras ya
instaladas y alerta cuando una persona no porta casco, chaleco reflejante o guantes.

Principio rector: apoya al personal de seguridad, no lo reemplaza. Sin biometria.

Integrantes:
- Eliud Aram Gamez Ramos
- Rosa Karina Orduna Puga
- Lehidy Itzarely Ibarra Reyes

No. de control para nombres de archivo: 22ISC006 [PENDIENTE: confirmar de quien]
Formato de entrega: UXA3.NoControl.pdf (sin espacios)
Valor: 40% de la calificacion de la unidad. Minimo aprobatorio 28/40.

Documentos de referencia (fuente de verdad, no contradecir):
- VigIA_EPP_Documento_Maestro.md (requisitos, decisiones, TDA)
- Guia_Proyecto_Asignatura_VCyML.pdf (rubricas por unidad)
- Ficha_Desarrollo_Ejemplo1_Verificacion_EPP.docx (preguntas guia, errores comunes)
- U1A3.22ISC006.pdf / U2A3.22ISC006.pdf / U3A3.22ISC006.pdf (reportes entregados)

---

## 2. Entorno de trabajo

Sistema: Windows 11 nativo. Editor: Visual Studio Code. Notebooks: Jupyter / VS Code.
Python local: 3.13.4 (.venv). TensorFlow 2.21 CPU. CPU: Intel Core i7-13620H.
Entrenamiento pesado: Google Colab gratuito (GPU T4). No se entrenara YOLO en local.
Shell: PowerShell 5.1 — NO soporta &&. Usar ; o lineas separadas.
Nube: Google Cloud Run, nivel gratuito permanente.
Todas las herramientas son gratuitas o de nivel gratuito. No se contrata nada.

Dataset: Roboflow Universe "PPE Detection", licencia CC BY 4.0.
URL: https://universe.roboflow.com/jerry-d0irw/ppe-detection-mabqa
Formato YOLOv8. 5 clases en orden: Gloves, Goggles, Hardhat, People, Safety Vest.
Splits: train 1124 / valid 60 / test 20 imagenes (total 1204).
Estructura: train|valid|test / images|labels + data.yaml en la raiz.

Nube U4: Hugging Face Spaces (Docker Space, CPU gratuito, sin metodo de pago).
Google Cloud Run descartado en F0: el alta exige cuenta de facturacion con verificacion
de pago, incompatible con costo cero (RNF3). Evidencia: resultados_u4/evidencia_alta_gcp_requerimiento_pago.png

GPU local: NVIDIA GeForce RTX 4060 Laptop, 8 GB VRAM, junto al i7-13620H.
Entrenamiento oficial de YOLO: local via Jupyter en VS Code (decision D10).

---

## 3. Estado de fases

| Fase | Contenido | Estado |
|---|---|---|
| U1 | Planeacion, requisitos, dataset, TDA, roles | CERRADA (entregada 2026-09-10) |
| U2 | Baseline MLP + comparacion de nube | CERRADA (entregada 2026-10-15) |
| U3 | CNN MobileNetV2 + fine-tuning + comparacion | CERRADA (entregada 2026-11-12) |
| F0 | PROYECTO.md, estructura de repo, entorno U4 | EN CURSO |
| F1 | API minima con CNN U3 + Docker + deploy Cloud Run | PENDIENTE |
| F2 | YOLOv8n en Colab + export ONNX + asociacion EPP-persona | PENDIENTE |
| F3 | Integracion YOLO a la API + tracker + histeresis + SQLite | PENDIENTE |
| F4 | Frontend web (foto, video en vivo, historico) | PENDIENTE |
| F5 | Pruebas con datos y video reales + metricas | PENDIENTE |
| F6 | Reporte U4 + presentacion + ensayo de demo | PENDIENTE |

Regla de oro del orden: F1 despliega ANTES de tener el modelo definitivo.
La guia advierte que un demo que falla en vivo pesa mucho. Los 5 pts de
"API desplegada en la nube" se aseguran temprano con el modelo que ya existe.

---

## 4. Decisiones tecnicas firmadas

### Heredadas de U1-U3 (NO se rediscuten)

- Recall prioritario sobre precision para "sin EPP" (Doc. Maestro 3.3).
  Falso negativo puede terminar en accidente; falso positivo solo cuesta una alerta.
- RF2: detectar por separado casco, chaleco y guantes. No una etiqueta "cumple/no cumple".
- Plataforma: web responsiva primero. Sin app movil nativa.
- Nube: Google Cloud Run. Descartada AWS Lambda por limite de 250 MB en ZIP
  y nivel gratuito de solo 12 meses (U2 seccion 8-9, confirmado en U3 seccion 10).
- Formulacion multi-etiqueta: salida sigmoide, binary_crossentropy. Las clases
  no son mutuamente excluyentes.
- Cloud Run: memoria 1-2 GiB, min-instances=0 para no consumir nivel gratuito.
- Sin identificacion biometrica (RNF4). Solo verificacion de equipo.

### Nuevas de U4

D1 — Modelo final: dos etapas.
  Etapa 1: YOLOv8n fine-tuneado sobre las anotaciones YOLO del dataset, imgsz=640.
  Etapa 2: asociacion geometrica EPP -> persona por contencion/IoU de cajas.
  Justificacion: la Tabla 1 de U3 muestra que la mediana de alto de un guante es
  28.25 px a 160 px y 113.00 px a 640 px. La deteccion a resolucion nativa resuelve
  por diseno el problema de resolucion documentado en U3. Los bounding boxes
  permiten ademas asociar cumplimiento a cada individuo (limitacion 1 de U3).

D2 — La CNN de U3 NO se descarta.
  cnn_final.keras (MobileNetV2, IMG_SIZE=160) se conserva como clasificador de
  escena en endpoint propio y como respaldo cuando no se detectan personas.
  Mantiene la continuidad U1->U2->U3->U4 que evalua la rubrica.

D3 — RNN: NO se integra LSTM/GRU en la arquitectura.
  La memoria temporal se implementa de forma explicita en el backend.
  Justificacion en tres puntos:
    a) No existen secuencias etiquetadas. El dataset son imagenes estaticas sin
       IDs de seguimiento ni anotacion temporal. Una GRU no tendria senal de
       supervision. Forzarla seria el "error comun" que advierte la ficha U4.
    b) El problema real (parpadeo de un cuadro, oclusion momentanea) se resuelve
       con tracker por IoU + buffer circular (deque) + histeresis k-de-n.
       El TDA cola ya esta justificado en U1 seccion 8 y Doc. Maestro seccion 8.
    c) Es auditable. Ante auditoria NOM-017-STPS-2001, la regla "3 de 5 cuadros
       consecutivos" se explica; una LSTM de caja negra no.
  Se MEDIRA la reduccion de alertas por parpadeo con y sin histeresis para
  sustentar la decision con evidencia, no solo con argumento.

D4 — Stack de despliegue: un solo contenedor.
  FastAPI + Uvicorn sirve la API REST y el frontend estatico en el mismo origen.
  Sin CORS, sin doble despliegue, una sola URL para la demo.
  Frontend: HTML + JS vanilla + Tailwind por CDN. Sin paso de build.
  Camara en vivo con getUserMedia + canvas (Streamlit no lo resuelve bien).

D5 — YOLO en produccion se ejecuta con ONNX Runtime, no con torch.
  Se exporta el .pt a .onnx tras entrenar. Reduce dependencias de ~2 GB a ~200 MB
  y mejora el arranque en frio de Cloud Run. Se mide y se documenta.
  TensorFlow se conserva unicamente para la CNN de U3.

D6 — Persistencia de incidencias (RF4): SQLite en el contenedor para operacion.
  Limitacion conocida y a documentar: el sistema de archivos de Cloud Run es
  efimero, se pierde al reiniciar la instancia. Migracion a Firestore (nivel
  gratuito) queda como fase opcional si el tiempo lo permite.
  No afirmar persistencia real en el reporte sin haberla implementado.

D7 reformulada — Sin min-instances que ajustar: el Space gratuito se pausa por
  inactividad. Regla operativa: despertarlo con una peticion HTTP minutos antes
  de capturas, pruebas o demostracion.

D8 — Cambio de plataforma de nube: Hugging Face Spaces sustituye a Cloud Run.
  Motivo: Cloud Run exige cuenta de facturacion con metodo de pago verificado;
  el equipo no contrata servicios de pago. HF Spaces ofrece nivel gratuito sin
  tarjeta, 2 vCPU / 16 GB RAM, URL publica HTTPS y despliegue Docker con el mismo
  Dockerfile del diseno original. Puerto del contenedor: 7860 (exigencia de HF).
  La comparacion GCP vs AWS de U2 se conserva como decision historica; el ajuste
  se documenta en U4 con la evidencia del requerimiento de pago.
  
D8 historica — Hugging Face Spaces evaluado y descartado el 2026-12-09: su nivel
  gratuito ya no ejecuta Docker ni Gradio (solo Static), segun evidencia
  resultados_u4/evidencia_hf_docker_requiere_pro.png. Segundo proveedor descartado
  por barrera de pago tras GCP (evidencia_alta_gcp_requerimiento_pago.png).

D9 — Plataforma final: Render Web Service (plan free, sin metodo de pago).
  Build desde GitHub, runtime Docker, puerto por variable PORT, pausa a los 15 min
  de inactividad. Extension de D5: el contenedor no incluye TensorFlow; la CNN de U3
  se convierte a ONNX con tf2onnx desde saved_model_final/ y ambos modelos corren
  con ONNX Runtime, para caber en los 512 MB de RAM del plan free.
  Plan B si Render exigiera tarjeta: PythonAnywhere free con adaptador WSGI.

D10 — Entrenamiento oficial de YOLOv8n: local, en la RTX 4060 Laptop (8 GB VRAM),
  mediante notebook Jupyter en VS Code con el kernel del venv. Colab gratuito queda
  como plan B documentado y como ruta de reproduccion para integrantes sin GPU.
  El notebook detecta el dispositivo automaticamente. Reformula la nota de entorno
  de F0 que decia "no se entrenara YOLO en local".
  

---

## 5. Inventario de artefactos

### Existentes (de U3, verificar que esten en el repo)

modelos_u3/cnn_final.keras ............ 20.80 MB, MobileNetV2 + fine-tuning
modelos_u3/saved_model_final/ ......... export TensorFlow Serving
modelos_u3/config_despliegue.json ..... img_size, clases, normalizacion, latencias
resultados_u3/ ........................ figuras PNG y tablas CSV del reporte U3
U3A3_proyecto.ipynb ................... notebook completo de U3

Metricas de referencia U3 (test, 20 imagenes, umbral 0.5):
  Gloves ...... P 1.0000  R 0.8333  F1 0.9091  soporte 6
  Goggles ..... P 0.0000  R 0.0000  F1 0.0000  soporte 0 (no evaluable)
  Hardhat ..... P 0.7333  R 0.8462  F1 0.7857  soporte 13
  People ...... P 0.0000  R 0.0000  F1 0.0000  soporte 2
  Safety Vest . P 0.8889  R 0.8000  F1 0.8421  soporte 10
  Micro: P 0.8276  R 0.7742  F1 0.8000. Exactitud por imagen 0.5500.
  Validacion post fine-tuning: val_loss 0.3293, AUC RF2 0.9157, AUC Gloves 0.9018.
  Latencia inferencia CPU lote=1: 92.8 ms. Extremo a extremo: 97.1 ms.

### Por generar en U4

api/ .................................. FastAPI: main, config, schemas, inference, logic, store
web/ .................................. index.html, app.js, styles.css
models/yolo_epp.onnx .................. detector exportado
Dockerfile / .dockerignore ............ contenedor unico
training/train_yolo.ipynb ............. entrenamiento en Colab
notebooks/U4A3_proyecto.ipynb ......... notebook de la unidad
resultados_u4/ ........................ metricas, figuras, evidencias
docs/arquitectura.md .................. endpoints, solicitudes, respuestas, diagrama
docs/U4A3.22ISC006.pdf ................ reporte final

Repo GitHub: https://github.com/HdNAEliud/vigia-epp (rama main)
URL publica: https://vigia-epp.onrender.com (Render, instancia free)
Commit desplegado: e531c47
Build Render: 36 s de clone a live (2026-12-09, 06:04:46 a 06:05:22 UTC)
Puerto inyectado por Render: 10000 (la API lo toma de la variable PORT)
Health check de plataforma: GET /health cada 5 s, configurado en el servicio

---

## 6. Rubrica U4 (40 pts, minimo 28) — a que fase responde cada criterio

| # | Criterio | Pts | Fase |
|---|---|---|---|
| 1 | Entrega puntual del proyecto completo | 2 | F6 |
| 2 | Modelo final integrado (+ RNN si aplica) | 4 | F2, F3 |
| 3 | Modelo/API desplegado en la nube | 5 | F1 |
| 4 | Arquitectura de despliegue documentada | 3 | F1, F6 |
| 5 | Aplicacion web/movil funcional | 5 | F4 |
| 6 | Probado con datos reales o nuevos | 3 | F5 |
| 7 | Material de apoyo preparado | 3 | F6 |
| 8 | Demostracion en vivo del sistema | 4 | F6 |
| 9 | Expone con claridad el proyecto | 3 | F6 |
| 10 | Responde con dominio a preguntas | 3 | F6 |
| 11 | Trabajo en equipo consistente | 5 | transversal |

Criterios 1, 11 y los de exposicion no dependen del codigo: son documentacion y
ensayo. No dejarlos al ultimo dia.

---

## 7. Reglas del agente

- Tono academico objetivo. CERO emojis en reportes, documentacion y codigo.
  Emojis permitidos solo en la conversacion de chat.
- Espanol tecnico latinoamericano. Sin relleno tipo "en el mundo actual".
- No inventar cifras. Toda metrica sale de una ejecucion real o se marca [PENDIENTE].
- No contradecir las decisiones firmadas de la seccion 4.
- Codigo por bloques pequenos y autocontenidos, no archivos completos de golpe.
  Cada bloque: proposito, codigo, verificacion. Se cierra antes de pasar al siguiente.
- Reporte y notebook se construyen en paralelo al codigo, no al final.
- PowerShell: usar ; no &&. Rutas con / dentro de Python, \ en shell.
- Ante un error raro: diagnosticar antes de acumular fixes a ciegas.
- Solo herramientas gratuitas o nivel gratuito. Nada de pago.
- Al cerrar cada fase: actualizar estado en seccion 3 y bitacora en seccion 10.

---

## 8. Pendientes abiertos

[ ] Confirmar fecha y hora exactas de la entrega U4 y de la exposicion
[ ] Confirmar a quien corresponde el no. de control 22ISC006
[ ] Verificar que cnn_final.keras y config_despliegue.json esten accesibles
[ ] Crear cuenta en Hugging Face y el Space "vigia-epp" (sdk: docker)
[ ] Verificar comportamiento de pausa por inactividad del Space free
[ ] Definir region de despliegue (sugerida us-central1 por nivel gratuito)
[ ] Conseguir video real de obra para F5 (fuente y licencia)
[ ] Logo institucional para portada del reporte
[ ] Decidir si Firestore entra en el alcance (D6)
[ ] Copiar dataset a data/ y confirmar conteos 1124/60/20
[ ] Torch CUDA verificado en el venv (True + nombre de GPU)

---

## 9. Roadmap detallado

F0 — Entorno y estructura
  Estructura de carpetas, .gitignore, entorno virtual, dependencias fijadas,
  verificacion de que TensorFlow carga cnn_final.keras. Cierre: entorno reproducible.

F1 — API minima desplegada (asegura criterio 3, 5 pts)
  FastAPI con /health y /predict/scene usando la CNN de U3.
  Dockerfile. Prueba local con uvicorn. Deploy a Cloud Run. URL publica anotada.
  docs/arquitectura.md iniciado con los endpoints reales.

F2 — Detector YOLOv8n
  Entrenamiento en Colab con GPU gratuita sobre el dataset existente.
  Evaluacion por clase (mAP, precision, recall). Export a ONNX.
  Logica de asociacion EPP->persona. Cierre: metricas comparables contra U3.

F3 — Integracion y memoria temporal
  Endpoint /predict/frame con deteccion por persona.
  Tracker por IoU. Buffer deque. Histeresis k-de-n. Veredicto por persona.
  SQLite de incidencias. Medicion del efecto de la histeresis.

F4 — Frontend
  Vista de foto (CU3, verificacion en acceso). Vista de video en vivo (CU1).
  Vista de historico (CU2). Responsivo, alertas por color, legible a pleno sol.

F5 — Pruebas con datos reales
  Imagenes nuevas fuera del dataset. Video real de obra.
  Latencia extremo a extremo en Cloud Run. Tabla de resultados para el reporte.

F6 — Reporte, presentacion y ensayo
  Reporte U4 contra la lista de cotejo, criterio por criterio.
  Presentacion. Guion de demo. Ensayo cronometrado. Plan B si falla la red.

---

## 10. Bitacora de sesiones

  2026-12-09 | Qwen + Takis | F0 iniciada. Revisados U1, U2, U3, Documento Maestro,
  Guia y Ficha. Firmadas decisiones D1-D7 de U4: dos etapas YOLO + asociacion,
  CNN de U3 conservada como respaldo, NO RNN con memoria temporal en backend,
  contenedor unico FastAPI + estaticos, YOLO en ONNX Runtime, SQLite con
  limitacion documentada, min-instances=1 solo el dia de la demo.
  Reordenadas las fases para desplegar en F1 en lugar de al final.
  Creado este PROYECTO.md.

  2026-12-09 | Qwen + Takis | F0 cerrada: bloque 0.2 verificado (TF 2.21.0, carga de
  cnn_final.keras con salida (None, 5), config con 12 claves).
  2026-12-09 | Qwen + Takis | D8 firmada: Hugging Face Spaces sustituye a Cloud Run tras
  el requerimiento de pago en el alta de GCP (captura guardada como evidencia). D7
  reformulada a despertar el Space antes de capturas y demo.

  2026-12-09 | Qwen + Takis | D8 descartada con evidencia: HF Spaces free ya no corre
  Docker. D9 firmada: Render free como plataforma final, contenedor onnxruntime-only,
  CNN de U3 convertida a ONNX desde saved_model_final/.

  2026-12-09 | Qwen + Takis | F1 cerrada: servicio live en https://vigia-epp.onrender.com
  con instancia free de Render. /health 200 OK verificado desde PC y desde celular.
  Build de 36 s, puerto inyectado 10000 respetado por api/config.py. Criterio 3 de la
  rubrica asegurado con el esqueleto; los modelos entran en F2 y F3.
  2026-12-09 | Qwen + Takis | F2 iniciada con bloques 2.1 (dataset a Drive) y 2.2 (CNN
  de U3 convertida a ONNX y verificada numericamente).

  2026-12-09 | Qwen + Takis | D10 firmada: entrenamiento oficial local en RTX 4060 Laptop;
  Colab queda como plan B y ruta para integrantes sin GPU. Bloque 2.1 reformulado:
  dataset copiado a data/ con ruta relativa, se cancela zip y subida a Drive.