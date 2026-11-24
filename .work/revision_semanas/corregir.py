from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json, shutil

SRC=Path('../../Semanas').resolve()
OUT=Path('outputs/Semanas corregidas').resolve()
BACK=Path('.work/revision_semanas/respaldo').resolve()
BACK.mkdir(exist_ok=True)
maps={
'Semana 1 y 2.docx':{
52:'Revisar el trabajo recepcional de Natalia Cancino Vega (2025) y distinguir su prototipo React de la base Django recibida, para delimitar las brechas y las adaptaciones propias de Hephys (HEP-01).',
55:'Revisión de requisitos y casos de uso: Se toman los requerimientos del antecedente como insumo de análisis. Su selección y trazabilidad deben respaldarse con la versión consultada; el inventario no demuestra implementación. (Ver Tabla 1).',
56:'Persistencia del prototipo: El antecedente describe un prototipo React con datos simulados en el navegador. Esta limitación se atribuye a ese prototipo; la base recibida para el proyecto actual utiliza Django y persistencia relacional en MySQL.',
57:'Diagnóstico de seguridad: Los riesgos de manipulación del estado del cliente orientan la revisión de autenticación, autorización y trazabilidad en servidor. Una vulnerabilidad de la base Django solo se considera confirmada cuando cuenta con evidencia y pasos de reproducción.',
58:'Revisión de la base recibida: Se documenta la distribución existente de modelos Django, vistas y servicios de negocio. La reutilización de esta arquitectura se distingue de las adaptaciones y módulos incorporados por el proyecto. (Ver Tabla 2).',
59:'Matriz de brechas: Se separan el prototipo React, la base Django recibida y la aportación propia. Las observaciones de diseño se distinguen de fallos reproducidos y de mejoras propuestas. (Ver Tabla 3).',
62:'Resultado del diagnóstico: El prototipo previo constituye un antecedente de interfaz y usabilidad. Sus resultados de evaluación no acreditan la seguridad ni la usabilidad de la versión Django actual; las nuevas mediciones corresponden a HEP-21 y HEP-22.',
63:'Criterios de seguridad: La revisión considera riesgos de acceso indebido, archivos y persistencia. Su implementación corresponde a Python y Django sobre MySQL. Las referencias de seguridad orientan el trabajo; no implican certificación ni cumplimiento probado.',
75:'Se relaciona con la consulta y actualización de solicitudes. Los estados internos de Django se distinguen de sus etiquetas de presentación; la actualización se observa al consultar nuevamente la solicitud, sin afirmar notificación en tiempo real.',
77:'Retoma patrones de navegación del antecedente para orientar la interfaz Django. La facilidad de uso de los nuevos módulos requiere evaluación propia.',
83:'Agrupa servicios de negocio, reglas académicas, validadores y operaciones con transaction.atomic(); coordina los modelos Django.',
85:'Define entidades, relaciones y restricciones mediante el ORM de Django. La conexión se configura en config/ y las transacciones de negocio se delimitan en servicios y vistas.',
87:'Contiene vistas Django y formularios del servidor; las plantillas HTML se encuentran en templates/ y los recursos estáticos en public/static/.',
91:'Almacena comprobantes sensibles fuera de los recursos públicos. La protección depende también de vistas de descarga que validan rol y propiedad.',
93:'Contiene recursos estáticos en public/static/. El acceso a la aplicación se resuelve mediante URLs y vistas Django, con ASGI o WSGI.',
95:'Contiene pruebas automatizadas. Su existencia debe distinguirse de una ejecución satisfactoria con fecha, entorno y resultados.',
105:'Reutilizar la persistencia de la base Django y adaptar sus servicios y modelos MySQL a los nuevos trámites.',
108:'Riesgo de evasión de controles del cliente; comprobarlo contra la versión evaluada antes de reportarlo como vulnerabilidad.',
109:'Aplicar login_required, rol_requerido y filtros de propiedad y ámbito en las vistas Django.',
115:'Trazabilidad del prototipo pendiente de respaldar con la fuente consultada.',
116:'La falta de evidencia en el prototipo no demuestra ausencia de bitácora en la base Django recibida.'},
'Semana 3 y 4.docx':{
62:'Modelar los flujos de Acreditación de Inglés y Traspaso de Asignaturas (HEP-02), identificando actores, documentos, estados y permisos que guían su adaptación en Django y MySQL.',
65:'Flujo de Inglés: Se documentan la carga del comprobante por el alumno y la revisión por la secretaria de grupo. Los certificados admitidos y las reglas de acreditación requieren respaldo institucional; el diseño del flujo no acredita su implementación.',
66:'Flujo de Traspaso: Se documentan los datos de procedencia y las equivalencias propuestas, el dictamen de coordinación y la resolución final de Secretaría Académica. La equivalencia requiere revisión académica; no se deriva automáticamente de los créditos.',
69:'Estados: El modelo actual guarda pendiente_academica, pendiente, pendiente_firma, aceptada, rechazada_academica y rechazada. MAPA_ESTATUS_DOCUMENTADO los presenta como Solicitado, En Revisión, Dictaminado, Autorizado o Rechazado; las etiquetas no son valores ENUM de MySQL.',
70:'Documentos: El flujo de Inglés contempla comprobante PDF. La revisión actual del código permite documentar validación por contenido, límite de 5 MB, nombre UUID y hash SHA-256; estos mecanismos no autentican la constancia ni prueban que existían durante este periodo.',
75:'El usuario se autentica con una cuenta de Hephys. Django valida sesión y rol; el inicio de sesión no implica integración con el acceso institucional de la UV.',
79:'Para Inglés: El alumno adjunta el comprobante PDF; la validación del servidor rechaza archivos que incumplen formato, contenido o tamaño.',
80:'Para Traspaso: El alumno registra procedencia, materias, créditos y calificaciones de origen y una propuesta de destino, sujeta a dictamen.',
82:'Para Inglés: El diseño prevé un archivo privado con nombre UUID y huella SHA-256. La versión actual incluye este control; la huella verifica integridad, no firma ni autenticidad.',
83:'Para Traspaso: La versión actual agrupa solicitud, expediente y detalles mediante transaction.atomic(). Su comportamiento y concurrencia deben respaldarse con resultados de pruebas en MySQL.',
84:'Paso 5 Revisión según el trámite',
85:'Inglés: la secretaria de grupo revisa solicitudes de sus alumnos. Traspaso: coordinación revisa inicialmente las equivalencias y puede rechazar o turnar el expediente a Secretaría Académica.',
86:'Paso 6 Dictamen y resolución',
87:'Inglés: la secretaria de grupo emite el dictamen. Traspaso: Secretaría Académica emite la resolución final después de la revisión de coordinación; coordinación no sustituye esta autorización.',
89:'La versión actual genera una resolución PDF con hash SHA-256 y descarga protegida. No implementa firma digital ni cifrado del PDF. El estado interno aceptada se presenta como Autorizado.',
91:'Estimaciones de planificación pendientes de validación institucional',
95:'Estimación total no medida',
105:'Causas propuestas de rechazo sujetas a lineamientos confirmados',
108:'Vigencia: confirmar en lineamientos institucionales el plazo aplicable antes de utilizarlo como criterio de rechazo.',
109:'Nivel o puntaje: confirmar el umbral exigido por el programa educativo; no se establece aquí una validación automática.',
110:'Institución emisora: cotejar su reconocimiento con la fuente institucional vigente y conservar evidencia de la revisión.',
112:'Contenido y créditos: la coordinación debe evaluar la equivalencia con criterios institucionales confirmados; no se establece un porcentaje mínimo sin fuente.',
113:'Documentación académica: confirmar los requisitos de autenticidad y anexos exigidos. El formulario actual de Traspaso registra materias y procedencia; no debe darse por implementada una carga de kárdex.',
114:'Calificación: confirmar la nota mínima institucional; el rango técnico de captura no equivale al criterio académico de aceptación.'},
'Semana 5 y 6.docx':{
51:'Documentar las historias de usuario y casos de abuso de los nuevos módulos de Inglés y Traspaso (HEP-03), con criterios verificables para la base Django y MySQL, distinguiendo diseño, implementación y validación.',
54:'Historias de usuario: Se especifican necesidades de alumno, secretaria de grupo, coordinación y Secretaría Académica, con criterios de aceptación para captura, revisión y seguimiento. El documento Historia de Usuario contiene los escenarios; su redacción no acredita su cumplimiento.',
55:'Casos de abuso: Se describen escenarios de archivos inválidos, manipulación de equivalencias, referencias directas y elevación de privilegios. Cada control propuesto debe vincularse con código y resultados de pruebas. (Ver Casos de Abuso).',
57:'Diseño centrado en el usuario: Las historias orientan la claridad de los flujos. Los resultados de usabilidad del prototipo previo no validan los módulos actuales; la evaluación SUS propia corresponde a HEP-21.',
58:'Seguridad desde los requisitos: Los casos de abuso definen controles esperados de sesión, rol, propiedad, carga de archivos e integridad. Su documentación no demuestra que las amenazas estén neutralizadas; las pruebas y su evidencia se registran por separado.'},
'Semana 8.docx':{
20:'28 DE SEPTIEMBRE AL 2 DE OCTUBRE',42:'28 DE SEPTIEMBRE AL 2 DE OCTUBRE',
56:'Documentar los requerimientos de persistencia y la conexión de Hephys mediante Django ORM y mysqlclient sobre MySQL (HEP-05), revisando configuración, credenciales, consultas y límites transaccionales de la base recibida.',
58:'El reporte corresponde al periodo planificado del 28 de septiembre al 2 de octubre de 2026. Se revisan los siguientes componentes de la base Django:',
59:'Conexión centralizada: config/database.py construye DATABASES y config/settings.py integra la configuración de Django. El backend es django.db.backends.mysql, con mysqlclient y variables de entorno leídas mediante python-decouple.',
60:'Consultas: Los modelos se consultan mediante el ORM de Django. Si se incorpora SQL directo, se deben enlazar parámetros, sin concatenar entradas del usuario. La parametrización no equivale a afirmar que toda consulta utiliza preparación nativa en el servidor.',
61:'Transacciones: InnoDB aporta el motor transaccional; transaction.atomic() delimita las operaciones de negocio. Las claves foráneas comprueban relaciones, pero por sí solas no garantizan atomicidad. Los flujos nuevos requieren pruebas propias.',
62:'Credenciales: DB_NAME, DB_USER, DB_PASSWORD, DB_HOST y DB_PORT se obtienen de variables de entorno. No se reproducen secretos en el reporte ni se incorporan al control de versiones.',
64:'Persistencia en capas: app/models/ define entidades del ORM; app/controllers/ contiene servicios de negocio; app/views/ contiene vistas y formularios; config/ centraliza ajustes y rutas. Se adapta la base recibida, sin atribuir su arquitectura completa como aportación nueva.',
65:'Manejo de fallos: Python emplea try/except y Django transaction.atomic() para revertir cambios de base de datos ante excepciones. Los archivos requieren limpieza explícita; no se revierten automáticamente por el rollback de MySQL.',
67:'Configuración Django ORM y MySQL',
68:'Backend: django.db.backends.mysql; driver: mysqlclient. Nombre, host, puerto y usuario se leen de variables de entorno.',
69:'Opciones: charset=utf8mb4 e init_command con STRICT_TRANS_TABLES, NO_ENGINE_SUBSTITUTION y ERROR_FOR_DIVISION_BY_ZERO.',
70:'Aislamiento: read committed. DB_SSL activa ssl_mode=REQUIRED y DB_SSL_CA permite indicar una CA; la configuración no prueba por sí misma una conexión TLS verificada.',
79:'ORM Django; parámetros enlazados cuando se requiera SQL directo.',
80:'Evitar la concatenación de datos externos en SQL; verificar cada consulta directa.',
82:'InnoDB y bloques transaction.atomic() en operaciones de negocio.',
83:'Revertir la operación completa ante fallos; documentar pruebas y limpieza de archivos.',
85:'select_for_update() en servicios que requieren bloqueo, dentro de transacciones.',
86:'Coordinar actualizaciones concurrentes; su eficacia debe comprobarse en MySQL con pruebas específicas.'},
'Semana 9 y 10.docx':{
57:'Revisar y documentar el modelo relacional de Hephys mediante modelos y migraciones Django sobre MySQL (HEP-06), distinguiendo entidades heredadas, cambios propios y tablas añadidas después de este periodo.',
60:'Modelo de datos: Se documentan los modelos User, Estudiante, Solicitud y BitacoraTransaccional y sus relaciones. Las migraciones representan la evolución del esquema; el anexo muestra campos de la versión actual y no sustituye un diccionario completo.',
61:'Integridad: Las relaciones y restricciones se separan de la atomicidad de negocio. InnoDB y claves foráneas no ejecutan por sí solos una operación compuesta; los servicios Django utilizan transaction.atomic() y necesitan pruebas de rollback y concurrencia.',
62:'Seguimiento: Solicitud dispone de un folio y de movimientos en BitacoraTransaccional. El modelo actual registra estatus anterior y nuevo, usuario y fecha; su cobertura debe comprobarse para cada operación.',
65:'Persistencia: La base Django recibida ya utiliza MySQL. La aportación consiste en revisar, documentar y adaptar el esquema a los nuevos flujos; no se presenta la persistencia heredada como una migración propia desde localStorage.',
66:'Trazabilidad: La bitácora permite consultar movimientos registrados. Sus restricciones de aplicación no equivalen a inmutabilidad de MySQL ni a una auditoría completa certificada.'},
'Semana 12.docx':{
57:'Revisar y adaptar la arquitectura Django, el ORM sobre MySQL y el control de acceso por roles de Hephys (HEP-08), identificando componentes heredados, cambios propios y verificaciones pendientes.',
59:'El periodo planificado es del 26 al 30 de octubre de 2026. La tarjeta HEP-08 continúa En Proceso; los siguientes componentes describen la arquitectura revisada, sin darla por cerrada:',
60:'Distribución de responsabilidades: config/ contiene ajustes y URLs; app/models/ define modelos ORM; app/controllers/ contiene servicios; app/views/ contiene vistas y formularios. templates/ y public/static/ proporcionan HTML, CSS y JavaScript.',
61:'Persistencia Django: config/database.py centraliza la conexión MySQL mediante mysqlclient. El ORM parametriza los valores de las consultas; transaction.atomic() agrupa cambios de negocio y select_for_update() bloquea filas en operaciones que lo requieren.',
62:'Autorización: rol_requerido combina login_required con la comprobación de request.user.rol. Las vistas aplican además filtros de propiedad y ámbito. El middleware de auditoría no sustituye estas comprobaciones. Los roles internos son alumno, secretaria_grupo, coordinador y administrador.',
64:'Base y aportación: El prototipo React es un antecedente distinto de la base Django recibida. Se revisan y adaptan controles del servidor y se incorporan nuevos módulos; no se atribuye la arquitectura completa al trabajo de esta semana.',
65:'Validación pendiente: La existencia de controles y pruebas no acredita una ejecución satisfactoria ni la ausencia de vulnerabilidades. Deben conservarse versión de código, entorno y resultados. Trello mantiene HEP-08 abierto hasta completar sus criterios y evidencia.',
67:'Anexo técnico de la versión actual'}
}

# Sustituir los anexos ficticios por campos comprobados del modelo actual.
def schema_map(offset):
 base={
 69:'Tabla usuarios',70:'Modelo User de Django; los datos académicos se relacionan mediante Estudiante.',
 71:'id (clave primaria automática de Django)',72:'username (VARCHAR(150), UNIQUE; matrícula o nómina)',
 73:'first_name y last_name (VARCHAR(150) cada uno)',74:'email (VARCHAR(254)); password (hash gestionado por Django)',
 75:'rol (VARCHAR(20)): alumno, secretaria_grupo, coordinador, administrador',
 76:'Tabla tramites',77:'Modelo Solicitud; estudiante_id referencia Estudiante, no directamente usuarios.',
 78:'id (clave primaria automática de Django)',79:'estudiante_id (FK a Estudiante)',
 80:'tipo_tramite (VARCHAR(20)): extraordinario, suficiencia, baja, alta, constancia, justificante, ingles, traspaso',
 81:'estado (VARCHAR(20)): pendiente_academica, rechazada_academica, pendiente, pendiente_firma, aceptada, rechazada',
 82:'folio (VARCHAR(50), UNIQUE; admite NULL en el modelo)',
 83:'documento_resolucion (FileField) y hash_resolucion (VARCHAR(64)); comprobante de Inglés en tabla separada',
 84:'fecha_solicitud (DateTimeField, auto_now_add)',85:'fecha_actualizacion (DateTimeField, auto_now)',
 86:'Tablas traspasos y detalles_traspaso de la versión actual',
 87:'Añadidas en migración 0005, posterior al periodo; la antigua detalle_traspasos se eliminó en 0003.',
 88:'traspasos: id, solicitud_id (OneToOne con tramites), institucion_origen y carrera_origen (VARCHAR(200))',
 89:'detalles_traspaso: id, traspaso_id (FK a traspasos con CASCADE)',
 90:'materia_origen (VARCHAR(200)) y clave_origen (VARCHAR(50))',
 91:'Procedencia institucional en traspasos; creditos_origen en detalles_traspaso',
 92:'calificacion_origen (DECIMAL(5,2), rango técnico 0 a 100)',
 93:'materia_destino_nombre (VARCHAR(200)) y materia_equivalente_id (FK opcional a ExperienciaEducativa)',
 94:'creditos_destino opcional; estado_equivalencia: pendiente, equivalente, no_equivalente',
 95:'Tabla bitacora_transaccional',96:'Modelo BitacoraTransaccional; registro de movimientos con restricciones de modificación en la aplicación.',
 97:'id (clave primaria automática de Django)',98:'id_tramite (columna FK a tramites.id; on_delete=PROTECT en Django)',
 99:'id_usuario_responsable (FK a usuarios.id; nullable, on_delete=SET_NULL)',
 100:'estatus_anterior (VARCHAR(50), puede estar vacío)',101:'estatus_nuevo (VARCHAR(50))',
 102:'comentarios (TEXT)',103:'fecha_movimiento (DateTimeField, auto_now_add)'}
 return {i+offset:t for i,t in base.items()}
maps['Semana 9 y 10.docx'].update(schema_map(0))
maps['Semana 12.docx'].update(schema_map(-1))

maps['Casos de Abuso.docx']={
71:'Control esperado en Django: validar extensión, contenido y tamaño del PDF; guardar con nombre UUID y hash SHA-256 fuera de los estáticos; autorizar cada descarga. Estos controles no detectan por sí solos una constancia académica falsificada: su autenticidad requiere cotejo institucional (HEP-09/10).',
76:'Control propuesto: verificar autenticidad y reutilización del certificado con la fuente institucional. ComprobanteIngles guarda archivo y hash, pero no contiene un folio de certificado con restricción UNIQUE. El bloqueo de solicitudes activas por alumno no evita reutilización entre alumnos (HEP-09/10).',
82:'Control en Django: validar datos y permisos en formularios y servicios, y someter la equivalencia al dictamen de coordinación. transaction.atomic() y las restricciones de MySQL preservan consistencia; no detectan por sí solas una equivalencia académica fraudulenta (HEP-12/13/20).',
90:'Control en Django: login_required y rol_requerido, más filtros de propiedad y ámbito en cada vista de detalle, descarga o actualización. Un rol válido no autoriza cualquier expediente. Comprobar solicitudes ajenas con distintos usuarios; no basta ocultar enlaces ni usar folios aleatorios (HEP-08/15).',
96:'Control en Django: sesión gestionada en servidor, rol leído de User.rol y comprobaciones antes de cada acción. Probar acceso sin sesión, cierre de sesión, rol incorrecto e intento de enviar un rol desde el cliente. Conservar resultados; las cookies de sesión seguras requieren configuración y verificación del despliegue (HEP-08/16).'}
maps['Historia de Usuario.docx']={
85:'HU-19. Recibir el dictamen de coordinación',
197:'HU-19. Recibir el dictamen de coordinación',
198:'Como Secretaría Académica, quiero recibir el Traspaso revisado por coordinación para emitir la resolución final de mi competencia.',
200:'Dado que coordinación dictaminó el expediente de Traspaso, cuando lo turna, entonces Secretaría Académica puede revisarlo en el estado interno pendiente.',
201:'Dado que falta el dictamen de coordinación, cuando se intenta emitir la resolución final, entonces el servidor rechaza la transición no permitida.',
88:'HU-20. Dictaminar equivalencias y turnar Traspaso',
203:'HU-20. Dictaminar equivalencias y turnar Traspaso',
204:'Como coordinación académica, quiero dictaminar las equivalencias de Traspaso y turnar el expediente a Secretaría Académica para que esta emita la resolución final.',
206:'Dado un Traspaso en pendiente_academica, cuando coordinación registra el dictamen y las equivalencias y confirma, entonces se guardan sus datos y la solicitud pasa a pendiente para Secretaría Académica.',
207:'Dado que el expediente ya fue turnado o resuelto, cuando se repite el dictamen inicial, entonces el servidor impide la transición inválida.',
209:'Como coordinación académica, quiero rechazar un expediente de Traspaso improcedente y registrar su motivo para comunicar el dictamen de mi etapa.',
211:'Dado un Traspaso en pendiente_academica, cuando coordinación confirma el rechazo con motivo, entonces la solicitud pasa a rechazada_academica y conserva responsable y fecha.',
231:'Como Secretaría Académica o personal autorizado en su ámbito, quiero consultar movimientos de solicitudes para identificar las acciones registradas y sus responsables.'}

notes={
'Semana 1 y 2.docx':'HEP-01 está en Terminados en Trello. El cierre documental requiere vincular diagnóstico, fuente comparada y versión de código; el estado de la tarjeta no certifica las pruebas.',
'Semana 3 y 4.docx':'HEP-02 está en Terminados como modelado. El código local actual contiene Inglés y Traspaso; HEP-10, HEP-12, HEP-13 y HEP-15 siguen en Tareas en Trello. Se requiere conciliar revisión y evidencia antes de cambiar sus estados.',
'Semana 5 y 6.docx':'HEP-03 está en Terminados. Vincular las historias y casos de abuso con sus flujos, criterios y pruebas. HEP-21 y HEP-22 siguen planificadas; no se declaran resultados propios de usabilidad o tiempos.',
'Semana 8.docx':'HEP-05 está en Terminados. Adjuntar evidencia de conexión y operaciones ORM. Inglés y Traspaso tienen código local posterior al periodo; sus pruebas no deben fecharse retroactivamente en este reporte.',
'Semana 9 y 10.docx':'HEP-06 está en Terminados. El anexo se concilia con los modelos locales actuales; no acredita que las tablas de las migraciones 0004 y 0005 existieran en octubre ni que estén aplicadas en una base desplegada.',
'Semana 12.docx':'HEP-08 continúa En Proceso. El código local actual incluye vistas de coordinación y nuevos flujos que no recoge TABLERO.md; su presencia se registra como evolución posterior, pendiente de conciliar con Trello y de adjuntar resultados de validación.',
'Historia de Usuario.docx':'Estas historias son criterios de aceptación, no resultados de pruebas. Se relacionan con HEP-03, HEP-08, HEP-09/10 y HEP-12/13/15. Inglés lo dictamina la secretaria de grupo; en Traspaso intervienen coordinación y después Secretaría Académica.',
'Casos de Abuso.docx':'Los escenarios se relacionan con HEP-03 y las verificaciones de HEP-08/09/10/12/13/15/16/19/20. Distinguir controles presentes, controles propuestos y resultados ejecutados; no se declara cumplimiento normativo ni ausencia de vulnerabilidades.'}

log=[]
for name, changes in maps.items():
 shutil.copy2(SRC/name,BACK/name)
 d=Document(SRC/name)
 ps=d.element.body.xpath('.//w:p')
 for i,text in changes.items():
  p=ps[i]
  assert not p.xpath('.//w:p'), f'Nested paragraph {name} {i}'
  ts=p.xpath('.//w:t')
  old=''.join(t.text or '' for t in ts)
  if not ts:
   r=OxmlElement('w:r');t=OxmlElement('w:t');r.append(t);p.append(r);ts=[t]
  for t in ts:t.text=''
  # Conservar la entradilla en negrita y el desarrollo en redonda.
  normal=next((t for t in ts[1:] if not t.getparent().xpath('./w:rPr/w:b')),None)
  bold=bool(ts[0].getparent().xpath('./w:rPr/w:b'))
  if bold and normal is not None and ':' in text:
   prefix,body=text.split(':',1)
   ts[0].text=prefix+':'
   normal.text=body
   normal.set(qn('xml:space'),'preserve')
  else:
   ts[0].text=text
  ts[0].set(qn('xml:space'),'preserve')
  log.append({'archivo':name,'parrafo':i,'antes':old,'despues':text})
 # Corregir los textos visibles de los índices; Word recalculará las páginas.
 for t in d.element.body.xpath('.//w:t'):
  if t.text:
   t.text=t.text.replace('Parámetros de Configuración del Servidor (PDO / MySQL)','Configuración Django ORM y MySQL').replace('Tabla: detalle_traspasos (Específica para Traspaso de Asignaturas)','Tablas traspasos y detalles_traspaso de la versión actual').replace('Tabla: bitacora_transaccional (Trazabilidad y Auditoría ACID)','Tabla bitacora_transaccional').replace('Paso 5: Revisión y Validación por Secretaría Académica','Paso 5 Revisión según el trámite').replace('Paso 6: Validación Final y Autorización por Coordinación','Paso 6 Dictamen y resolución')
 d.add_heading('Actualización técnica al 9 de noviembre de 2026',level=1)
 d.add_paragraph(notes[name])
 d.add_paragraph('Esta actualización conserva el periodo del reporte y distingue el estado histórico de la versión actual. Fuentes: tablero HEPHYS (https://trello.com/b/xavq6Elk/hephys), modelos y migraciones Django, configuración y servicios del repositorio local. La revisión de código no equivale a ejecutar pruebas ni a obtener aprobación académica.')
 settings=d.settings.element
 flag=settings.find(qn('w:updateFields'))
 if flag is None:flag=OxmlElement('w:updateFields');settings.append(flag)
 flag.set(qn('w:val'),'true')
 d.save(OUT/name)
Path('.work/revision_semanas/cambios.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(maps)} documentos corregidos; {len(log)} párrafos actualizados')
