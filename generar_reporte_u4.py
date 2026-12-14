# generar_reporte_u4.py v2 — reporte U4 ampliado con espaciado y figuras identificadas (F6-3).
# Reproducible: python generar_reporte_u4.py
from pathlib import Path
import json
import shutil
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_BREAK, WD_ALIGN_PARAGRAPH

RAIZ = Path(__file__).resolve().parent
PLANTILLA = RAIZ / 'docs' / 'plantilla_reporte.docx'
SALIDA = RAIZ / 'docs' / 'U4A3.22ISC006.docx'
RUTA_F42 = RAIZ / 'resultados_u4' / 'f4_4_2'
RUTA_F41 = RAIZ / 'resultados_u4' / 'f4_4_1'
FIGS = RAIZ / 'resultados_u4' / 'f6_figuras'

FIG_TRAIN = RAIZ / 'resultados_u4' / 'yolo_train_v1' / 'results.png'
FIG_CM = RAIZ / 'resultados_u4' / 'yolo_test_v1' / 'confusion_matrix.png'
FIG_PR = RAIZ / 'resultados_u4' / 'yolo_test_v1' / 'BoxPR_curve.png'
FIG_BARRIDO = FIGS / 'fig_f6_barrido_h27.png'

def elegir_fig1():
    ev = RUTA_F42 / 'evidencia_f4b2_live.json'
    if ev.exists():
        with open(ev, 'r', encoding='utf-8-sig') as f:
            d = json.load(f)
        pils = []
        def walk(x):
            if isinstance(x, dict):
                [walk(v) for v in x.values()]
            elif isinstance(x, list):
                [walk(v) for v in x]
            elif isinstance(x, str) and x.lower().endswith('.png'):
                pils.append(x)
        walk(d)
        for nombre in pils:
            cand = RUTA_F42 / Path(nombre).name
            if cand.exists():
                return cand, 'referenciada por evidencia_f4b2_live.json'
    return RUTA_F42 / 'Captura de pantalla 2026-12-12 232239.png', 'default: captura mas reciente de f4_4_2'

FIG1_SRC, FIG1_WHY = elegir_fig1()
COPIAS = {FIG1_SRC: FIGS / 'fig_f1_app.png',
          RUTA_F42 / 'Captura de pantalla 2026-12-12 221157.png': FIGS / 'fig_f5_local_f4b2.png',
          RUTA_F41 / 'captura_y1_offline_foto.png': FIGS / 'fig_f6_y1_offline_foto.png',
          RUTA_F41 / 'captura_y1_offline_historico.png': FIGS / 'fig_f7_y1_offline_historico.png'}
for src, dst in COPIAS.items():
    shutil.copy2(src, dst)
print(f"Figura 1 origen: {FIG1_SRC.name} ({FIG1_WHY})")

doc = docx.Document(str(PLANTILLA))

# ---- Espaciado global: interlineado 1.5 y separaciones (solicitud del equipo) ----
st = doc.styles['Normal']
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(8)
for nombre in ['List Bullet', 'Bibliography']:
    s = doc.styles[nombre]
    s.paragraph_format.line_spacing = 1.5
    s.paragraph_format.space_after = Pt(6)
for nombre, antes, desp in [('Heading 1', 18, 8), ('Heading 2', 12, 6)]:
    s = doc.styles[nombre]
    s.paragraph_format.space_before = Pt(antes)
    s.paragraph_format.space_after = Pt(desp)
    s.paragraph_format.line_spacing = 1.15

# ---- Portada ----
paras = doc.paragraphs
def set_text(p, texto):
    if p.runs:
        p.runs[0].text = texto
        for r in p.runs[1:]:
            r.text = ''
    else:
        p.add_run(texto)
set_text(paras[4], 'Informe de Proyecto U4: Integracion y despliegue del')
set_text(paras[5], 'sistema completo de verificacion de EPP (VigIA EPP)')
set_text(paras[6], '')
set_text(paras[24], '    FECHA: 14/12/2026')

idx_h1 = next(i for i, p in enumerate(doc.paragraphs) if p.style.name == 'Heading 1')
for p in list(doc.paragraphs)[idx_h1:]:
    p._element.getparent().remove(p._element)
for t in list(doc.tables):
    t._element.getparent().remove(t._element)
for p in list(doc.paragraphs):
    if p.style.name.startswith('toc') or p.style.name == 'TOC Heading' or 'TOC' in p._element.xml:
        p._element.getparent().remove(p._element)

def h1(t):
    doc.add_page_break()
    doc.add_paragraph(t, style='Heading 1')
def h2(t): doc.add_paragraph(t, style='Heading 2')
def p(t): doc.add_paragraph(t, style='Normal')
def bul(t): doc.add_paragraph(t, style='List Bullet')
def tabla(titulo, headers, rows):
    p(titulo)
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    try:
        t.style = 'Table Grid'
    except Exception:
        pass
    for j, htext in enumerate(headers):
        c = t.rows[0].cells[j]
        c.text = htext
        for r in c.paragraphs[0].runs:
            r.bold = True
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            t.rows[i].cells[j].text = str(val)
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing = 1.0
    sp.paragraph_format.space_after = Pt(10)
def figura(ruta, caption):
    pre = doc.add_paragraph()
    pre.paragraph_format.line_spacing = 1.0
    pre.paragraph_format.space_before = Pt(8)
    pre.paragraph_format.space_after = Pt(2)
    doc.add_picture(str(ruta), width=Inches(5.8))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph(caption, style='Normal')
    cap.paragraph_format.space_after = Pt(16)
def diagrama(lineas):
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing = 1.0
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(10)
    for i, ln in enumerate(lineas):
        r = par.add_run(ln)
        r.font.name = 'Consolas'
        r.font.size = Pt(8.5)
        if i < len(lineas) - 1:
            r.add_break(WD_BREAK.LINE)

# ================= CUERPO U4 =================
h1('1. Introduccion')
p('El presente documento corresponde a la Unidad 4 del proyecto VigIA EPP, cuyo objetivo es '
  'verificar el uso de Equipo de Proteccion Personal (casco, chaleco reflejante y guantes) en '
  'obras de construccion mediante vision por computadora. Esta fase integra y despliega el '
  'sistema completo: modelo de deteccion por persona, API REST en la nube, aplicacion web de '
  'consumo y pruebas con datos reales, sobre lo construido en las Unidades 1 a 3.')
p('En la Unidad 2 se demostro que el baseline MLP no cumple el requisito RF2 (F1 0.0000 en '
  'guantes). En la Unidad 3 se reemplazo por una CNN MobileNetV2 con fine-tuning a nivel de '
  'imagen. La Unidad 4 migra a deteccion por persona con YOLOv8n fine-tuneado mas asociacion '
  'geometrica, conserva la CNN de U3 como clasificador de escena de respaldo, anade memoria '
  'temporal explicita sin capas recurrentes (decision D3, justificada en la seccion 2.3) y '
  'despliega todo en un servicio gratuito en la nube consumido por una aplicacion web.')
p('El documento se organiza contra los once criterios de la lista de cotejo de la Unidad 4: '
  'modelo final integrado (seccion 2), despliegue en la nube (3), arquitectura documentada (4), '
  'aplicacion web (5), pruebas con datos reales (6), limitaciones y trabajo futuro (7), material '
  'y demostracion (8), exposicion y dominio (9), trabajo en equipo (10), conclusiones (11) y '
  'referencias, con tres apendices: correspondencia con la rubrica, decisiones firmadas y '
  'hallazgos relevantes.')

h1('2. Modelo final integrado')
h2('2.1 Pipeline de dos etapas y umbrales congelados')
p('La etapa de EPP usa YOLOv8n fine-tuneado sobre el dataset PPE Detection (Roboflow Universe, '
  'CC BY 4.0) con imgsz 640 y letterbox cv2 INTER_LINEAR con pad 114 (D13), NMS por clase y '
  'umbrales congelados sobre validacion (D12): Gloves 0.20, Goggles 0.20, Hardhat 0.35, '
  'Safety Vest 0.25, iou_nms 0.45. La etapa de persona usa YOLOv8n COCO original a imgsz 320, '
  'clase 0, conf 0.25 (D11), con recall de cobertura 11/12 en valid y 3/3 en test y 7.4 ms por '
  'cuadro; existe porque la clase People del fine-tune no es operativa (H13). La asociacion '
  'geometrica EPP a persona se realiza en el marco original y produce por persona las listas '
  'present, missing y el veredicto compliant, que es la forma operativa del RF2: saber que '
  'elemento falta, no solo cumple o no cumple.')
h2('2.2 Entrenamiento del detector')
p('El fine-tune de YOLOv8n se ejecuto localmente (D10) sobre RTX 4060 Laptop: 38 de 50 epocas '
  'programadas, mejor epoca 28, fitness 0.3275, 5.7 minutos, batch 16, imgsz 640 y semilla 42. '
  'En validacion: precision 0.5111, recall 0.6283, mAP50 0.5414 y mAP50-95 0.3046. La Figura 1 '
  'muestra las curvas de entrenamiento.')
figura(FIG_TRAIN, 'Figura 1. Curvas de entrenamiento del fine-tune YOLOv8n '
       '(resultados_u4/yolo_train_v1/results.png).')
h2('2.3 Memoria temporal sin LSTM ni GRU (D3)')
p('La guia del proyecto integra el componente recurrente solo si el problema lo requiere, y la '
  'ficha de desarrollo senala como error comun anadir LSTM o GRU sin poder explicar que problema '
  'concreto resuelven. Este proyecto requiere memoria entre cuadros, pero no una red recurrente '
  'entrenada, por tres razones: no existen secuencias etiquetadas de video con veredicto por '
  'cuadro para entrenar una RNN; el parpadeo de detecciones se resuelve en la capa de aplicacion '
  'con una regla auditable; y ante la NOM-017-STPS-2001 conviene una memoria explicable cuadro a '
  'cuadro. La memoria implementada es un tracker IoU 0.3 con deque maxlen 5 e histeresis k=3 de '
  'n=5, alerta por flanco de subida y max_age 5. Medicion: 14 alertas crudas se reducen a 1 '
  '(92.9 por ciento), con confirmacion en cuadro 11 mixta y 12 limpia; k-de-n cuenta violaciones '
  'en ventana, no consecutivas (H23).')
h2('2.4 Clasificador de escena de respaldo (D2)')
p('La CNN MobileNetV2 de U3, exportada a cnn_scene.onnx, sirve el endpoint /predict/scene como '
  'respaldo cuando no hay personas detectadas. No sustituye el veredicto por persona. Hereda la '
  'omision de anotacion de chaleco del dataset (H17), propiedad del etiquetado y no del modelo.')
h2('2.5 Evaluacion del modelo integrado')
p('El modelo se evaluo una sola vez sobre el split de test de 20 imagenes con un protocolo fijo '
  'a conf 0.5 a nivel de instancia. La Tabla 1 compara contra la Tabla 4 de U3; los soportes '
  'difieren porque U3 cuenta imagenes con la clase (nivel imagen) y U4 cuenta instancias '
  'anotadas (nivel instancia) sobre las mismas 20 imagenes, por lo que los delta comparan '
  'trayectoria entre unidades, no el mismo nivel de tarea.')
tabla('Tabla 1. Protocolo fijo U4 (nivel instancia) contra U3 Tabla 4 (nivel imagen), test de 20 imagenes.',
      ['Clase', 'gt U4', 'Precision U4', 'Recall U4', 'F1 U4', 'F1 U3', 'Delta F1'],
      [['Gloves', 10, '1.000', '0.900', '0.947', '0.9091', '+0.038'],
       ['Goggles', 0, '0.000', '0.000', '0.000', '0.0000', '0.000'],
       ['Hardhat', 15, '0.579', '0.733', '0.647', '0.7857', '-0.139'],
       ['People', 3, '0.000', '0.000', '0.000', '0.0000', '0.000'],
       ['Safety Vest', 16, '0.818', '0.562', '0.667', '0.8421', '-0.175']])
bul('Micro (recomputado): precision 0.7250, recall 0.6591, F1 0.6905 (TP 29, FP 11, FN 15).')
bul('Macro 4 clases: 0.5653. Macro 5 con Goggles 0: 0.4522 contra 0.5074 de U3 (nivel imagen).')
tabla('Tabla 2. Protocolo ultralytics sobre el mismo test.',
      ['Metrica', 'Valor'],
      [['Precision', '0.9337'], ['Recall', '0.5659'],
       ['mAP50', '0.6663'], ['mAP50-95', '0.3954']])
p('Lectura honesta: el protocolo fijo prioriza recall de ausencia conforme a la seccion 3.3 del '
  'Documento Maestro (mejor una alerta de mas que un falso negativo), lo que explica la precision '
  'moderada en Hardhat y Safety Vest frente al protocolo de U3. Las Figuras 2 y 3 muestran la '
  'matriz de confusion y las curvas de precision-recall del protocolo ultralytics.')
figura(FIG_CM, 'Figura 2. Matriz de confusion del test (resultados_u4/yolo_test_v1/confusion_matrix.png).')
figura(FIG_PR, 'Figura 3. Curvas precision-recall por clase del test '
       '(resultados_u4/yolo_test_v1/BoxPR_curve.png).')

h1('3. Despliegue en la nube y costos')
p('El sistema corre en un Render Web Service free sin metodo de pago (0.1 CPU, 512 MB), con '
  'auto-deploy desde GitHub main y build medido de 36 s. Un solo contenedor Docker sirve la API '
  'FastAPI 0.115.6 con Uvicorn 0.34.0 y el frontend estatico en el mismo origen (D4); los tres '
  'modelos viajan en ONNX con onnxruntime 1.20.1, sin TensorFlow ni torch (D5). Memoria medida en '
  'contenedor: RSS idle 73.8 MB, cargado 204.3 MB, delta 130.5 MB, headroom 307.7 MB. Bajo la '
  'cuota CFS de 0.1 CPU, fijar un hilo por sesion redujo la mediana de /predict/frame de 6698 ms '
  'a 1194 ms (H22), cumpliendo RNF1. Incidentes de despliegue documentados y corregidos: pin de '
  'opencv por version de distribucion 5.1.0.95 (H20) y COPY selectivo que dejaba modelos fuera '
  'de la imagen (H21).')
tabla('Tabla 3. Costo del proyecto completo por recurso.',
      ['Recurso', 'Proveedor / licencia', 'Costo'],
      [['Nube (API y frontend)', 'Render Web Service free, sin metodo de pago', '0'],
       ['Dataset', 'Roboflow Universe, CC BY 4.0', '0'],
       ['Repositorio y CI de deploy', 'GitHub publico con auto-deploy', '0'],
       ['Entrenamiento', 'GPU local propia (RTX 4060 Laptop)', '0'],
       ['Documentacion y reporte', 'Word / LibreOffice y python-docx', '0'],
       ['Total sostenido del proyecto', 'Evidencia en H6', '0']])

h1('4. Arquitectura de despliegue')
p('El diagrama de texto siguiente resume la arquitectura; el detalle de endpoints con formatos '
  'de solicitud y respuesta vive en docs/arquitectura.md (135 lineas, contenido real versionado).')
diagrama([
    'Navegador (PC / tablet / telefono)',
    '    |  HTTPS, mismo origen',
    '    v',
    'Render Web Service free - contenedor Docker',
    '    FastAPI 0.115.6 + Uvicorn 0.34.0',
    '    |-- StaticFiles("/") -> web/  (montado al final)',
    '    |-- /health',
    '    |-- /predict/frame  -> pipeline 2 etapas + asociacion + tracker',
    '    |-- /predict/scene  -> CNN de escena (U3)',
    '    |-- /incidencias, /incidencias/{id}/evidencia -> SQLite',
    '    v',
    'onnxruntime 1.20.1 (CPU) + OpenCV headless 5.1.0.95',
    'models/yolo_epp.onnx, yolo_person.onnx, cnn_scene.onnx'])
tabla('Tabla 4. Endpoints publicos.',
      ['Endpoint', 'Metodo', 'Proposito'],
      [['/health', 'GET', 'Health check, despertar el servicio (D7), pastilla de estado'],
       ['/predict/frame', 'POST', 'Veredicto por persona; con session_id activa tracker e incidencias'],
       ['/predict/scene', 'POST', 'Probabilidades de escena (respaldo D2)'],
       ['/incidencias', 'GET', 'Historico filtrable por sesion'],
       ['/incidencias/{id}/evidencia', 'GET', 'JPEG de evidencia de la alerta']])
p('Sin session_id el endpoint /predict/frame es stateless: no crea sesion, no emite alertas y no '
  'escribe incidencia, verificado con bateria de deltas y control positivo.')

h1('5. Aplicacion web y verificacion')
p('La aplicacion web (HTML, CSS y JavaScript vanilla, sin Tailwind CDN, D17) consume la API '
  'desplegada y cubre los tres casos de uso: CU1 monitoreo en video con tres fuentes (camara, '
  'archivo, foto), CU2 historico de incidencias con evidencia y CU3 verificacion por foto con '
  'veredicto verde o rojo. El contrato de version de frontend (D16) garantiza identidad entre lo '
  'desplegado y lo verificado mediante marcadores en los tres archivos y cache busting; el '
  'marcador vigente es f4b-2. El tema cumple contrastes y objetivos tactiles de 44 px (D14) y '
  'las etiquetas en espanol son solo de presentacion (D15). La verificacion funcional se realiza '
  'in-page con export JSON desde el autodiagnostico, no con fragmentos de consola.')
tabla('Tabla 5. Verificacion funcional de la aplicacion (cierre F4 y fix f4b-2).',
      ['Criterio', 'Resultado'],
      [['Integridad de archivos y marcadores', 'f4b-2 / f4b-2 / cargado'],
       ['Consola durante corrida live', '0 errores'],
       ['Video live', '6 cuadros, 1 alerta por flanco, 1282 ms'],
       ['Video local (K1)', '108 cuadros, 139 ms por cuadro, incidencias 13 y 14'],
       ['Boton Detener', 'libera la camara'],
       ['Objetivos tactiles a 375 px', '44 px, PASS'],
       ['Contrastes tema claro', '17.85 / 3.30 / 4.83'],
       ['Plan B sin red (Y1)', 'consola 5 fallidas, recuperacion sin recarga']])
figura(FIGS / 'fig_f1_app.png', 'Figura 4. Aplicacion web VigIA EPP (frontend f4b-2) contra el '
       'servicio live build f3-ses-1: modo video con overlay de cajas, veredicto por persona y '
       'alerta con elemento faltante.')
figura(FIGS / 'fig_f5_local_f4b2.png', 'Figura 5. Verificacion local del frontend f4b-2 '
       '(bateria K1-K6): modo video con overlay y panel de alertas confirmadas.')
figura(FIGS / 'fig_f6_y1_offline_foto.png', 'Figura 6. Plan B sin red (Y1): modo foto con '
       'veredicto operando offline; la consola registra las peticiones fallidas y la interfaz se '
       'recupera sin recarga.')
figura(FIGS / 'fig_f7_y1_offline_historico.png', 'Figura 7. Plan B sin red (Y1): historico CU2 '
       'operando offline con evidencia local.')

h1('6. Pruebas con datos reales y nuevos')
h2('6.1 Protocolo F5')
p('Se capturaron 12 fotografias y video con telefono propio, mas re-encuadre vertical 1080x1440. '
  'El ground truth se escribio ANTES de consultar al modelo. Las 12 imagenes se enviaron al '
  'endpoint stateless /predict/frame del servicio live.')
h2('6.2 Concordancia por elemento y encuadre de seguridad')
tabla('Tabla 6. Concordancia F5 por elemento (12 imagenes).',
      ['Elemento', 'Aciertos', 'Total', 'Tasa'],
      [['Casco', 9, 12, '75.0 %'], ['Chaleco', 10, 12, '83.3 %'],
       ['Guantes', 2, 12, '16.7 %'], ['Veredicto global', 8, 12, '66.7 %']])
tabla('Tabla 7. Encuadre de seguridad (positivo: imagen con al menos un elemento ausente).',
      ['Cantidad', 'Valor'],
      [['TP (sin EPP detectado)', 8], ['FN (falsos cumple)', 0],
       ['FP (alertas de mas)', 4], ['TN', 0],
       ['Recall sin EPP', '8/8 = 1.000'], ['Precision sin EPP', '8/12 = 0.667']])
p('El encuadre que protege a las personas cumple: ninguna imagen con EPP incompleto fue marcada '
  'como cumplida (cero falsos cumple). Las cuatro alertas de mas estan sobredeterminadas: Gloves '
  'aparece en las cuatro (H27) y Hardhat en tres (colapso de confianza, seccion 6.5).')
h2('6.3 Guantes en dato nuevo (H27) y barrido de umbrales')
p('Con dato nuevo la concordancia cruda de guantes es 2/12 y el veredicto 8/12 (criterio F5-C3 '
  'FAIL documentado como H27). El barrido de umbrales sobre el forense muestra concordancia '
  'cruda pre-asociacion 2, 2, 6, 7 para conf 0.20, 0.10, 0.05 y 0.01; la lectura a nivel persona '
  'documentada es 2, 2, 6, 9 (la diferencia en 0.01 corresponde a cajas espurias en imagenes GT '
  'negativas que quedan sin asignar). En el umbral de produccion 0.20 ambas lecturas coinciden '
  'en 2/12. La descomposicion del fallo: colapso de confianza (cajas presentes con conf '
  '0.0536-0.0818), miss total en 3 imagenes, asociacion no asignada en img_010 (conf 0.3042) y '
  'falso positivo de contenido en img_011 (conf 0.3003). La escala queda descartada: las cajas '
  'genuinas miden 130.1-346.8 px. Causa: apariencia fuera de distribucion (guante de nitrilo '
  'azul marino con puno blanco, exteriores). No se movieron los umbrales D12 ni la asociacion.')
figura(FIG_BARRIDO, 'Figura 8. Barrido H27: concordancia cruda de Gloves por umbral de '
       'confianza, con D12 congelado en 0.20 (notebook notebooks/U4A3_proyecto.ipynb).')
h2('6.4 Latencias')
tabla('Tabla 8. Latencias F5 contra el servicio live (12 llamadas).',
      ['Estadistico', 'Valor'],
      [['Primera llamada (carga de modelos)', '2518 ms'],
       ['Regimen: mediana', '1297 ms'], ['Regimen: maximo', '1508 ms'],
       ['RNF1 video (<= 3000 ms por cuadro)', 'CUMPLE']])
p('Nota de reconciliacion: el valor 1322 ms reportado preliminarmente provenia de una mediana '
  'sobre valores ordenados eliminando el minimo en lugar de la primera llamada; el espejo del '
  'notebook corrige el estadistico a 1297 ms sin tocar los datos.')
h2('6.5 Hallazgo H31: colapso de confianza de Hardhat en dato nuevo')
p('Los tres fallos de casco en imagenes completas (img_002, img_003, img_004) son colapso de '
  'confianza relativo al umbral D12 de 0.35: dos sin caja ni a conf 0.20 y una con caja en el '
  'intervalo 0.20-0.35. A conf 0.01 todas las imagenes GT casco-si presentan caja Hardhat, es '
  'decir, cero misses totales. Pertenece a la misma familia de apariencia fuera de distribucion '
  'que H27. No se movio ningun umbral.')
h2('6.6 Video propio y encuadre vertical')
p('El video horizontal de 1280 px limita el letterbox por ancho (r 0.5) y deja a la persona en '
  'aproximadamente 323-337 px dentro del tensor, contra 548-623 px de las fotos verticales (H28). '
  'El re-encuadre vertical 1080x1440 coloca a la persona en 1122 px del marco 960x1280, '
  'aproximadamente 561 px en tensor, y produjo 1 alerta (incidente 3, pista 0, cuadro 3, missing '
  'Gloves, bbox de aproximadamente 1082 px en marco 1280), consistente con H27 en direccion '
  'segura. Las transiciones y la camara en mano producen veredictos vacilantes que no se usan '
  'como evidencia de veredicto (H29).')

h1('7. Limitaciones y trabajo futuro')
bul('SQLite vive en /tmp del contenedor: el historico es efimero entre reinicios y swaps (D6). '
    'Trabajo futuro: Firestore opcional, por defecto no.')
bul('El servicio gratuito duerme tras aproximadamente 15 min sin trafico (D7); regla operativa: '
    'despertar con una peticion antes de capturas, pruebas o demo.')
bul('H17: omision de anotacion de Safety Vest en un subconjunto del dataset, heredada por el '
    'detector y por la CNN de escena; mitigacion fuera de alcance U4.')
bul('H27 y H31: domain gap de Gloves y colapso de Hardhat en dato nuevo; mitigaciones futuras: '
    'datos dificiles de guantes, re-particion estratificada, perdida ponderada.')
bul('RNF4: el panel no implementa autenticacion en U4; desviacion conocida; el sistema no realiza '
    'identificacion biometrica.')

h1('8. Material de apoyo y plan de demostracion')
p('El material comprende un video de demostracion de hasta 5 minutos con el guion de cinco '
  'tramos de la Tabla 9, capturas frescas de CU3 verde y rojo, CU1 con overlay, CU2 y '
  'Diagnostico, y el video vertical 1080x1440 como material de apoyo y seguro. Plan B en tres '
  'niveles (docs/arquitectura.md, seccion 7): video grabado, fuentes alternativas en la app '
  '(archivo de video o foto fija) y servido local con uvicorn si falla el internet del aula.')
tabla('Tabla 9. Guion del video de demostracion (tope 5 minutos).',
      ['Tramo', 'Contenido', 'Ventana'],
      [[1, 'Gancho: camara en vivo, persona 70-80 % del alto, camara fija', '0:00-0:45'],
       [2, 'CU3 foto: veredicto verde y veredicto rojo', '0:45-1:45'],
       [3, 'CU1 video: alerta por flanco con elemento faltante', '1:45-3:15'],
       [4, 'CU2 historico: incidencia con evidencia JPEG', '3:15-4:15'],
       [5, 'Cierre: PPE-104 verde y autodiagnostico', '4:15-5:00']])

h1('9. Exposicion, dominio del tema y ensayo')
p('La exposicion esta a cargo de Rosa Karina Orduña Puga y Lehidy Itzarely Ibarra Reyes, con '
  'ensayo cronometrado antes del 2026-12-16. La preparacion de preguntas cubre los puntos donde '
  'el proyecto tiene decisiones defendibles:')
bul('Por que no hay LSTM ni GRU y que mide exactamente la memoria implementada (D3, 14 a 1).')
bul('Por que no se movieron los umbrales ante H27 y H31 (D12, recall prioritario 3.3).')
bul('Que es H17 y por que es propiedad del dataset y no del modelo.')
bul('Diferencia entre concordancia cruda y a nivel persona en el barrido H27.')
bul('H28 y H29: por que el encuadre vertical y por que las transiciones no son evidencia.')
bul('H30: la carrera de arranque de camara y su fix f4b-2 verificado local y live.')
bul('D6 y D7: persistencia efimera y sueño del servicio gratuito, con reglas operativas.')
bul('Costo cero sostenido y evidencia (H6).')

h1('10. Trabajo en equipo')
tabla('Tabla 10. Roles en la Unidad 4.',
      ['Integrante', 'Rol U4', 'Responsabilidades'],
      [['Eliud Aram Gamez Ramos', 'Coordinacion tecnica / arquitectura',
        'API, frontend, notebook, video de demo, ensamblado del reporte'],
       ['Rosa Karina Orduña Puga', 'Revision tecnica cruzada / co-exposicion',
        'Revision del reporte contra lista de cotejo; narrativa del modelo'],
       ['Lehidy Itzarely Ibarra Reyes', 'Validacion de evidencias / logistica / co-exposicion',
        'Verificacion criterio por criterio, material de apoyo, plan B sin red, ensayo']])
p('Todo el trabajo vive en el repositorio Git con bitacora por sesion; cada integrante reviso el '
  'reporte completo antes de la entrega, y la validacion de evidencias se realizo criterio por '
  'criterio contra la lista de cotejo.')

h1('11. Conclusiones')
bul('El sistema completo esta integrado y vivo: deteccion por persona, API en nube gratuita, '
    'aplicacion web y pruebas con datos propios, cumpliendo el recorrido de las cuatro unidades.')
bul('El RF2 queda satisfecho en su forma operativa: veredicto por persona con elemento faltante, '
    'no solo cumple o no cumple.')
bul('El encuadre de seguridad cumple: recall sin EPP 8/8 con cero falsos cumple en dato nuevo.')
bul('La memoria temporal requerida por el dominio se resolvio sin LSTM ni GRU, con una regla '
    'auditable medida: 14 alertas crudas a 1 (92.9 por ciento).')
bul('Los fallos en dato nuevo (H27, H31) quedan caracterizados con causa y sin mover umbrales, '
    'como evidencia de metodo y no como deuda oculta.')
bul('El proyecto completo opera con herramientas y nube gratuitas, con costo cero sostenido.')

h1('Referencias')
for ref in [
    'Roboflow Universe. (2025). PPE Detection Dataset [Conjunto de datos]. '
    'https://universe.roboflow.com/jerry-d0irw/ppe-detection-mabqa',
    'Documento Maestro VigIA EPP. (2026). Especificaciones del proyecto.',
    'Guia del Proyecto de Asignatura. (2026). Vision por Computadora y Machine Learning '
    '(INM-2508). Instituto Tecnologico Superior de Ebano.',
    'Ficha de Desarrollo - Ejemplo 1: Verificacion de EPP. (2026). Pistas para construir un '
    'sistema que detecta equipo de proteccion personal.',
    'Secretaria del Trabajo y Prevision Social. (2001). Norma Oficial Mexicana NOM-017-STPS-2001, '
    'Equipo de proteccion personal. Diario Oficial de la Federacion. https://www.dof.gob.mx/',
    'Goodfellow, I., Bengio, Y., & Courville, A. (2016). Deep learning. MIT Press. '
    'https://www.deeplearningbook.org/',
    'Szeliski, R. (2022). Computer vision: Algorithms and applications (2.a ed.). Springer. '
    'https://szeliski.org/Book/',
    'Render Documentation. (2026). Free instance limits and web services. https://render.com/docs',
]:
    doc.add_paragraph(ref, style='Bibliography')

h1('Apendice A. Correspondencia con la lista de cotejo U4')
tabla('Tabla 11. Criterio de la rubrica contra seccion y evidencia del reporte.',
      ['#', 'Criterio', 'Seccion / evidencia'],
      [[1, 'Entrega puntual del proyecto completo', 'Repo main, commit de cierre F6-3'],
       [2, 'Modelo final integrado (+ RNN si aplica)', 'Seccion 2 (D1, D2, D3, D11, D12, D13)'],
       [3, 'Modelo/API desplegado en la nube', 'Seccion 3 (Render free, build f3-ses-1, Tabla 3)'],
       [4, 'Arquitectura de despliegue documentada', 'Seccion 4 y docs/arquitectura.md'],
       [5, 'Aplicacion web/movil funcional', 'Seccion 5, Tabla 5 y Figuras 4 a 7'],
       [6, 'Probado con datos reales o nuevos', 'Seccion 6 (F5, H27, H31, Figura 8)'],
       [7, 'Material de apoyo preparado', 'Seccion 8 (Tabla 9, video, capturas, video vertical)'],
       [8, 'Demostracion en vivo del sistema', 'Seccion 8 (D18, plan B tres niveles)'],
       [9, 'Expone con claridad el proyecto', 'Seccion 9 (ensayo cronometrado)'],
       [10, 'Responde con dominio a preguntas', 'Seccion 9 (ocho preguntas preparadas)'],
       [11, 'Trabajo en equipo consistente', 'Seccion 10, Tabla 10 y bitacora Git']])

h1('Apendice B. Decisiones firmadas de la Unidad 4')
tabla('Tabla 12. Decisiones D1 a D18 en una linea.',
      ['ID', 'Decision'],
      [['D1', 'Dos etapas: YOLOv8n fine-tuneado imgsz 640 mas asociacion geometrica EPP a persona'],
       ['D2', 'CNN de U3 como clasificador de escena y respaldo sin personas'],
       ['D3', 'Sin LSTM/GRU: memoria temporal explicita medida (14 a 1)'],
       ['D4', 'Un contenedor FastAPI mas Uvicorn sirve API y estaticos en el mismo origen'],
       ['D5', 'Produccion con ONNX Runtime; contenedor sin TensorFlow ni torch'],
       ['D6', 'Incidencias en SQLite efimero del contenedor; Firestore opcional no'],
       ['D7', 'Servicio free duerme: despertar con peticion antes de medir o demostrar'],
       ['D8', 'HF Spaces descartado (Docker/Gradio de pago)'],
       ['D9', 'Render free sin tarjeta; plan B PythonAnywhere no fue necesario'],
       ['D10', 'Entrenamiento oficial local en RTX 4060; Colab plan B'],
       ['D11', 'Localizador de personas YOLOv8n COCO 320 conf 0.25'],
       ['D12', 'Umbrales congelados sobre valid; no se mueven ante H27 ni H31'],
       ['D13', 'Letterbox cv2 INTER_LINEAR pad 114; opencv headless 5.1.0.95'],
       ['D14', 'Tema institucional con contrastes y tactiles de 44 px'],
       ['D15', 'Traduccion solo en presentacion; ontologia canonica en API y reporte'],
       ['D16', 'Contrato de version de frontend; marcador vigente f4b-2'],
       ['D17', 'Sin Tailwind CDN; styles.css autosuficiente; habilita plan B sin red'],
       ['D18', 'Demo en vivo con narrativa que trabaja con H27; video vertical como seguro']])

h1('Apendice C. Hallazgos relevantes para el reporte')
tabla('Tabla 13. Hallazgos con causa y estado.',
      ['ID', 'Hallazgo', 'Causa / estado'],
      [['H17', 'Omision GT de Safety Vest en subconjunto', 'Propiedad del etiquetado; heredada por detector y CNN; mitigacion fuera de alcance'],
       ['H20', 'Pin de opencv por version inexistente', 'Corregido a 5.1.0.95; pinear por version de distribucion'],
       ['H21', 'COPY selectivo dejo modelos fuera de imagen', 'Corregido COPY models/'],
       ['H22', 'Pools sobre-suscritos bajo cuota CFS', 'Un hilo por sesion: 6698 a 1194 ms'],
       ['H27', 'Domain gap de Gloves en dato nuevo', 'Crudo 2/12 explicado por colapso de confianza; umbrales congelados'],
       ['H28', 'Letterbox limitado por ancho en video horizontal', 'Mitigado con re-encuadre vertical 1080x1440'],
       ['H29', 'Veredictos vacilantes en transiciones', 'No se usan como evidencia; camara fija para demo'],
       ['H30', 'Carrera de arranque de camara en frontend', 'Cerrada con fix f4b-2; K1-K6 y L1-L3 PASS'],
       ['H31', 'Colapso de confianza Hardhat en dato nuevo', 'Tres fallos bajo D12 0.35; cero misses totales a 0.01']])

doc.save(str(SALIDA))
print(f"Guardado: {SALIDA} ({SALIDA.stat().st_size} B)")
print(f"Parrafos: {len(doc.paragraphs)} | Tablas: {len(doc.tables)}")