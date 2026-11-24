# Preguntas probables para la presentación de Hephys (Proyecta TI)

Guía de preparación basada en el póster **«Sistema de Trámites Escolares —
Prototipo web HEPHYS»** y en el código actual del repositorio.

> Regla de oro: **no prometer más de lo que el repositorio demuestra**.
> Es mejor decir «está implementado y probado en el entorno local» que
> «es seguro» o «ya está en producción».
>
> Para una defensa centrada en seguridad, usa
> [`PREGUNTAS-SEGURIDAD.md`](PREGUNTAS-SEGURIDAD.md): modelo de amenazas,
> controles, límites y demo de 5 minutos.

---

## 1. Discurso de 60 segundos (para abrir o cerrar)

> Hephys es un prototipo web para la Facultad de Estadística e Informática que
> concentra dos trámites que hoy dependen de revisión manual y documentos
> dispersos: la **acreditación de idioma** y el **reconocimiento de estudios
> por equivalencia o revalidación**. El alumno envía su comprobante o sus
> materias, consulta en el portal en qué estado va su solicitud y, cuando la
> autoridad correspondiente dictamina, descarga su resolución. El personal
> revisa en un panel con permisos por rol, registra su dictamen y queda
> trazabilidad de quién decidió, cuándo y con qué motivo. Está construido con
> Python, Django y MySQL; los documentos viven fuera de la zona pública y las
> resoluciones de Inglés se guardan cifradas con AES-256-GCM. La base Django y
> los cuatro trámites heredados se reutilizan; la aportación de esta etapa son
> los dos módulos del póster, su modelo de datos, sus paneles, sus controles de
> acceso y sus pruebas.

---

## 2. Datos duros que conviene memorizar

| Dato | Valor actual |
|---|---|
| Stack | Python 3.12, Django 6.0.5, MySQL 8, mysqlclient, WhiteNoise, Gunicorn |
| Base de datos | `hephys_db`, 21 tablas InnoDB, `utf8mb4`, modo estricto, `READ COMMITTED` |
| Roles | Alumno, secretaría de grupo, coordinación, Secretaría Académica (`administrador`) |
| Módulos del póster | Acreditación de Inglés y Traspaso de Asignaturas (reconocimiento de estudios) |
| Pruebas | **128 pruebas en MySQL 8.0.46** (23/11/2026), sin fallos; la corrida tardó 626.982 s |
| Cifrado | AES-256-GCM para la resolución PDF de **Inglés**; clave de 32 bytes en `HEPHYS_RESOLUTION_KEY` |
| Integridad | SHA-256 del PDF en claro, registrado en MySQL y verificado antes de entregar |
| Archivos | `storage/secure_uploads/acreditacion_ingles` y `storage/resoluciones`, fuera de `public/` |
| Despliegue | Preparado para Render (Gunicorn + WhiteNoise + MySQL + `/health`); no hay despliegue institucional documentado |

---

## 3. Preguntas por bloque

### A. Problema, alcance y usuarios

**P: ¿Cuál es el problema exacto que resuelve Hephys?**
R: La revisión manual y la información dispersa retrasan dos trámites: la
acreditación de idioma y la equivalencia/revalidación de experiencias
educativas. El alumno no sabe en qué va su solicitud y el personal pierde
tiempo buscando documentos y justificando decisiones. Hephys concentra el
envío, la revisión, el dictamen y la consulta en un solo portal.

**P: ¿Por qué solo dos módulos y no los cuatro trámites del póster?**
R: El póster presenta la evolución de Hephys (justificante, constancia,
examen extraordinario y altas/bajas) y marca dos módulos como los de **esta
etapa**: comprobante de idioma y reconocimiento de estudios. Los cuatro
trámites heredados ya tienen lógica en la base recibida, pero sus pantallas
completas no son el alcance de esta entrega.

**P: ¿Quiénes son los usuarios y qué hace cada uno?**
R: El **alumno** envía y consulta sus solicitudes; la **secretaría de grupo**
revisa a sus alumnos asignados, excepto Inglés; **coordinación** dictamina las
equivalencias de Traspaso; la **Secretaría Académica** configura periodos,
oferta y cupos, y emite el dictamen final de Inglés y Traspaso.

**P: ¿Cómo era el proceso antes y cómo es ahora?**
R: Antes el alumno entregaba documentos físicos o dispersos y preguntaba
presencialmente por el estado; ahora hay un formulario, un estado consultable,
un panel de revisión y una resolución descargable. No se eliminó la revisión
humana: se ordenó y se dejó evidencia.

**P: ¿El sistema valida que el comprobante de idioma sea auténtico?**
R: **No.** El sistema valida que sea un PDF legible, de tamaño permitido, sin
contraseña y con estructura abierta; la autenticidad académica la revisa el
personal. La validación técnica no sustituye la verificación con la institución
emisora. Es una limitación que conviene decir en voz alta.

**P: ¿Qué pasa si el alumno sube un PDF falso o alterado?**
R: El sistema no puede probar que el contenido sea verdadero. Puede rechazar
archivos corruptos, cifrados o demasiado grandes, y deja el comprobante
disponible para revisión humana. La integridad del archivo **después** de
subido sí se comprueba con SHA-256.

**P: ¿Esto ya lo hace una plataforma comercial? ¿Cuál es la innovación?**
R: La innovación no es tecnológica: Django y MySQL son estándar. La aportación
es la **adaptación al flujo real de la FEI**, con separación de funciones,
trazabilidad y documentos privados para dos trámites concretos. Es un prototipo
institucional, no un producto comercial.

**P: ¿Qué se heredó y qué es aportación propia?**
R: Se heredan la base Django, la autenticación, el ORM, los modelos base, la
bitácora, los paneles y la lógica de los cuatro trámites previos. La aportación
de esta etapa son los módulos de Inglés y Traspaso, sus modelos y migraciones,
los paneles de dictamen, la resolución PDF, el cifrado de la resolución de
Inglés, la matriz de roles y las pruebas.

---

### B. Metodología (PDCA + DCU)

**P: ¿Cómo aplicaron PDCA y DCU?**
R: **Planear:** se levantaron las tareas de alumnos y personal y se acordaron
requisitos (documentos de las semanas 3 y 4, historias de usuario y casos de
abuso). **Hacer:** se construyeron prototipos y el flujo funcional.
**Verificar:** se contrastó con pruebas automatizadas y revisión de pantallas.
**Actuar:** se corrigieron hallazgos y se documentaron las brechas. El DCU se
refleja en el diseño de las pantallas y en la revisión con usuarios, aunque la
evaluación formal con SUS todavía está pendiente.

**P: ¿Con cuántos usuarios validaron? ¿Qué instrumentos usaron?**
R: La validación documentada es funcional y de revisión de flujos; **no hay
todavía un estudio SUS con participantes**. Decir «hicimos observación y
revisión de tareas» es correcto; decir «validamos con N usuarios» sin evidencia
no lo es.

**P: ¿Qué cambió después de la retroalimentación?**
R: Se ajustaron los flujos y la interfaz: panel único por rol, navegación
institucional, formularios de Inglés y Traspaso, y separación de la aprobación
de Inglés hacia la Secretaría Académica. Los detalles están en `docs/DISENO.md`
y en el historial de cambios del repositorio.

**P: ¿Por qué PDCA y no Scrum?**
R: PDCA encaja con un proyecto académico de mejora continua y ciclos cortos de
prototipo-revisión. Scrum también sería válido, pero no fue el marco acordado;
lo importante es que el ciclo se vea en las iteraciones y en la documentación.

**P: ¿Cómo se relacionan las historias de usuario con las pruebas?**
R: Cada flujo crítico tiene pruebas que reproducen la historia: envío,
duplicados, permisos, dictamen, rechazo, descarga y rollback. La matriz de
roles, por ejemplo, prueba 4 roles × 4 paneles y las acciones POST ajenas.

---

### C. Arquitectura y tecnología

**P: ¿Por qué Django, Python y MySQL?**
R: Django aporta autenticación, ORM, CSRF, migraciones y administración sin
inventar infraestructura; Python es el lenguaje de la base recibida; MySQL 8
ofrece InnoDB, transacciones ACID y el modelo relacional documentado. No se
necesitan características específicas de otro motor.

**P: ¿Por qué una sola app de Django?**
R: Las capas documentadas (`app/models`, `app/controllers`, `app/views`,
`config/urls`, `templates`, `public`, `storage`) viven dentro de una app para
mantener el proyecto pequeño y evitar ciclos de importación. La separación es
por carpetas y responsabilidades, no por microservicios.

**P: ¿Cómo se comunican las capas?**
R: La vista recibe la petición y valida la entrada; el controlador
(`app/controllers`) aplica reglas y transacciones; el modelo (`app/models`)
persiste con el ORM. Las plantillas solo presentan. Los servicios de Traspaso y
las resoluciones son ejemplos claros de esa separación.

**P: ¿Por qué no React o una SPA?**
R: La base recibida es Django con plantillas y el equipo es pequeño. El
renderizado en servidor simplifica autenticación, CSRF y despliegue; el
JavaScript se usa solo para interacción (modales, filtros, navegación parcial).
Una SPA sería posible, pero no era necesaria para el alcance.

**P: ¿Cómo se despliega?**
R: La configuración está preparada para Render: Gunicorn, WhiteNoise para
estáticos, MySQL administrado, variables de entorno y sonda `/health`.
**No hay evidencia de un despliegue institucional autorizado**; lo validado es
el entorno local y la base de pruebas.

**P: ¿Qué pasa si MySQL no responde?**
R: `/health` responde 503 y la aplicación no debe recibir tráfico. No hay alta
disponibilidad ni réplica: es una sola base. Para producción harían falta
respaldo, restauración probada y monitoreo.

**P: ¿Qué es `/health`?**
R: Una sonda que consulta la base y responde 200 con
`{"status": "ok", "database": "ok"}` o 503 si falla. Sirve para que el
balanceador no envíe tráfico a una instancia rota.

---

### D. Base de datos y transacciones

**P: ¿Cuántas tablas tiene el esquema y por qué?**
R: 21 tablas: 9 del modelo relacional (usuarios, estudiantes, secretarias,
trámites, bitácora, comprobantes de pago, comprobantes de Inglés, traspasos y
detalles de traspaso), 6 de apoyo (periodos, calendario, experiencias
educativas, oferta, carreras y horarios de examen) y 6 de infraestructura
Django (permisos, admin, content types, migraciones, sesiones y caché).

**P: ¿Por qué `traspasos` y `detalles_traspaso` son tablas separadas?**
R: Un expediente de traspaso tiene **muchas** materias de origen. La relación
1:N evita repetir institución y datos del expediente en cada materia y permite
aplicar restricciones por detalle (créditos, calificación, equivalencia).

**P: ¿Qué restricciones garantizan la integridad?**
R: Llaves foráneas, folio único, unicidad de `(traspaso, materia_origen)`,
`CHECK` de calificación entre 0 y 100 y créditos ≥ 1, modo estricto de MySQL,
InnoDB y validación en los formularios. La base y la aplicación validan en
capas distintas.

**P: ¿Cómo evitan solicitudes duplicadas?**
R: El servicio bloquea la fila del estudiante con `select_for_update()` y
comprueba si ya hay una solicitud activa dentro de la misma transacción. En
Traspaso, además, la unicidad de materia por expediente impide duplicados.

**P: ¿Qué pasa si falla uno de los detalles del traspaso?**
R: Toda la operación está dentro de `transaction.atomic()`: si un detalle viola
una restricción, se revierte la solicitud, el expediente y los detalles. Hay
pruebas que insertan una materia repetida y verifican que no queda nada a
medias.

**P: ¿Cómo manejan la concurrencia?**
R: Con bloqueo de fila (`select_for_update`) y transacciones. El diseño evita
que dos decisiones simultáneas avancen; la segunda encuentra el estado ya
cambiado y recibe 409. **No hay una prueba dedicada de concurrencia real**; está
reconocido como pendiente (HEP-20).

**P: ¿Por qué no guardan los archivos en la base de datos?**
R: Los archivos grandes no deben inflar las tablas ni las transacciones. Se
guardan en disco privado y en MySQL solo viven metadatos, nombre UUID, tamaño y
hash. La desventaja es que el respaldo debe incluir base, carpeta y clave.

**P: ¿Cómo se genera el folio?**
R: En el servidor, con `secrets`, formato `HPH-AAAAMMDD-XXXXXXXX`, y es único
en la base. No se acepta desde el formulario; así no se puede adivinar el folio
de otro alumno.

---

### E. Seguridad y privacidad

**P: ¿Cómo evitan que un alumno vea la solicitud de otro (IDOR)?**
R: Ninguna descarga confía en el id de la URL. `_solicitudes_visibles` filtra
por propietario o ámbito y luego se usa `get_object_or_404`. Un alumno ajeno
recibe 404, no 403, para no confirmar que el expediente existe. Hay pruebas con
otro alumno, otra secretaría y coordinación.

**P: ¿Cómo funciona la autorización?**
R: Cada vista lleva `@rol_requerido`, que exige sesión y comprueba
`usuarios.rol`. Además, las consultas filtran por propiedad o ámbito. Ocultar
un botón no es seguridad: el servidor rechaza la acción aunque se invoque la URL
directamente. La matriz 4×4 lo prueba.

**P: ¿Por qué la secretaría de grupo no puede aprobar Inglés?**
R: Es separación de funciones: HEP-10 asigna el dictamen de Inglés a la
Secretaría Académica. La secretaría de grupo puede consultar el comprobante de
sus alumnos, pero sus rutas de aprobación excluyen Inglés. Así una sola persona
no concentra revisión y autorización.

**P: ¿Qué cifran exactamente?**
R: La **resolución PDF de Inglés** se cifra con AES-256-GCM antes de escribirla
en disco; el archivo termina en `.pdf.enc`, con un nonce aleatorio de 12 bytes
y el id de la solicitud como dato asociado. Al descargar, primero se comprueban
rol y propiedad, después se descifra y se verifica el SHA-256. Los comprobantes
subidos por el alumno **no** se cifran en reposo; viven en almacenamiento
privado.

**P: ¿Por qué AES-GCM y no AES-CBC?**
R: GCM es cifrado autenticado: confidencialidad y detección de alteraciones en
una sola operación. Un modo sin autenticación exigiría un MAC aparte y es más
fácil de implementar mal.

**P: ¿El hash SHA-256 es una firma digital?**
R: **No.** El hash detecta alteraciones, pero no prueba quién emitió el
documento. Una firma digital requiere una PKI, certificados y custodia de
llaves que el proyecto no tiene. El PDF lo dice expresamente: «Este documento
no contiene una firma digital». El cifrado protege la confidencialidad en
reposo; el hash aporta integridad; ninguno aporta no repudio.

**P: ¿Dónde está la clave de cifrado y qué pasa si se pierde?**
R: En `HEPHYS_RESOLUTION_KEY`, 32 bytes en hexadecimal, fuera del código y de
git. En producción debe venir de un gestor de secretos y custodiarse una copia
de recuperación separada. Si se pierde, las resoluciones existentes quedan
ilegibles. Rotar la clave exige descifrar con la anterior y volver a cifrar;
hoy es un procedimiento documentado, no automatizado.

**P: ¿Por qué la resolución de Traspaso no está cifrada?**
R: El requisito de cifrado de HEP-10 se acotó a Inglés. La resolución de
Traspaso usa almacenamiento privado y hash, pero no AES. **Es una
inconsistencia reconocida**; unificarla es trabajo futuro. No conviene decir
«todas las resoluciones están cifradas».

**P: ¿Cómo validan los PDF?**
R: Extensión `.pdf`, tamaño máximo (5 MB en Inglés), cabecera `%PDF-`, final
`%%EOF`, apertura con `pdfplumber`, al menos una página y rechazo de documentos
con contraseña. No es un antivirus ni elimina JavaScript o adjuntos internos.

**P: ¿Cómo protegen CSRF y XSS?**
R: `CsrfViewMiddleware` activo y `{% csrf_token %}` en los formularios; las
plantillas escapan la salida por defecto y no se usa `|safe` ni `mark_safe`, ni
se inserta HTML sin escapar. No hay una prueba formal de XSS en navegador ni un
DAST; está pendiente.

**P: ¿Cómo evitan fuerza bruta?**
R: 5 intentos fallidos por usuario + IP y 20 por usuario desde cualquier IP,
con bloqueo de 15 minutos en la caché compartida de la base. No sustituye un
WAF ni un monitoreo de producción.

**P: ¿Qué pasa con los datos personales?**
R: Se limita el acceso por rol y los archivos no son públicos. **No hay todavía
aviso de privacidad, política de retención ni evaluación formal de protección
de datos**; es un punto a revisar antes de producción.

**P: ¿Por qué no hay firma digital?**
R: Porque no existe una PKI institucional ni custodia de llaves de los
firmantes. Añadir una firma sin ese respaldo sería simular seguridad. El
sistema deja trazabilidad (quién, cuándo, dictamen) y integridad (hash), pero no
no repudio legal.

---

### F. Pruebas y calidad

**P: ¿Cuántas pruebas tienen y qué cubren?**
R: La corrida completa del 23 de noviembre de 2026 en MySQL 8.0.46 terminó con
**128 pruebas correctas** (626.982 s). Cubren autenticación, matriz de roles,
IDOR, CSRF, PDF inválido, duplicados, dictamen, rechazo, descarga, hash
alterado, cifrado en disco, rollback y bitácora. El conteo exacto está en el
log de esa corrida.

**P: ¿Qué es la prueba omitida en SQLite?**
R: Una prueba verifica que el motor sea InnoDB y el charset `utf8mb4`; en el
arnés temporal de SQLite se omite porque esas características son de MySQL. En
MySQL corre normalmente.

**P: ¿Hicieron TDD?**
R: No se puede afirmar TDD estricto. Sí hay pruebas automatizadas por flujo y
pruebas de regresión añadidas al corregir fallos. Decir «desarrollo guiado por
pruebas en los flujos críticos» es más preciso que «TDD».

**P: ¿Cómo prueban el rollback?**
R: Se simula un fallo al guardar o se inserta un detalle que viola una
restricción; después se verifica que no quedaron solicitud, expediente, detalles
ni archivo huérfano. También se prueba que el estado no cambió.

**P: ¿Prueban concurrencia real?**
R: No con hilos o conexiones simultáneas. El código usa bloqueo de fila y
transacciones, y hay pruebas secuenciales de duplicados y transiciones. La
prueba de concurrencia y el informe de auditoría están pendientes (HEP-20).

**P: ¿Qué herramientas de seguridad usaron?**
R: Pruebas funcionales de Django y revisión de configuración (`check --deploy`).
No hay SAST, DAST ni pentest documentados; están en HEP-18 y HEP-19.

**P: ¿Cómo evitan regresiones?**
R: La suite completa se ejecuta antes de cerrar un cambio; `manage.py check`
comprueba la configuración y `makemigrations --check` detecta modelos sin
migración. La documentación `TABLERO.md` exige evidencia para cerrar tarjetas.

---

### G. Resultados, limitaciones y trabajo futuro

**P: ¿Qué resultados pueden mostrar?**
R: Un flujo funcional de punta a punta para ambos módulos: envío, consulta,
revisión por rol, dictamen, resolución y descarga. Además, una suite de más de
100 pruebas y una base de 21 tablas InnoDB. No hay todavía métricas de tiempo
ni SUS.

**P: ¿Cómo saben que es mejor que el proceso manual?**
R: Todavía **no lo midieron**. El prototipo elimina pasos de búsqueda y
centraliza el estado, pero la comparación formal de tiempos es HEP-22. Decir
«reduce el tiempo» sin datos sería una afirmación sin evidencia.

**P: ¿Qué falta para producción?**
R: Despliegue institucional autorizado, respaldos y restauración probados,
monitoreo, gestión de claves, pentest/SAST/DAST, revisión de privacidad,
accesibilidad, pruebas de carga/concurrencia, notificaciones y unificar el
cifrado de las resoluciones de Traspaso.

**P: ¿Qué harían con más tiempo?**
R: Validación SUS con estudiantes y personal, medición de tiempos, pentest,
rotación de claves, almacenamiento de objetos, notificaciones por correo,
prueba de concurrencia y auditoría de inmutabilidad a nivel de base.

**P: ¿Cuál es la principal limitación del trabajo?**
R: Que es un prototipo local: la seguridad está probada en lo funcional, pero
no hay pentest, despliegue real ni evaluación formal de usuarios. Reconocerlo
da más credibilidad que ocultarlo.

**P: ¿Cómo se garantiza la validez de los resultados?**
R: Con pruebas reproducibles, base de pruebas separada, evidencias en
`outputs/` y documentos que separan «implementado», «parcial» y «planeado».
No se presentan entregas académicas como aprobaciones.

---

### H. Demo y preguntas operativas

**P: Muéstrame el flujo completo.**
R: Ten listas cuatro sesiones: alumno (envía), secretaría de grupo (consulta
comprobante de sus alumnos, no dictamina Inglés), coordinación (dictamina
Traspaso) y Secretaría Académica (dictamina Inglés y resuelve Traspaso). Muestra
el cambio de estado en «Mis solicitudes» y la descarga de la resolución.

**P: ¿Qué pasa si apruebo dos veces?**
R: La segunda petición recibe **409** y no genera otro PDF ni otro movimiento de
bitácora. La prueba verifica que el archivo y el estado se conservan.

**P: ¿Qué pasa si cambio el id en la URL?**
R: 404. La consulta se filtra por propietario/ámbito antes de buscar el objeto.

**P: ¿Dónde queda el archivo que subió el alumno?**
R: En `storage/secure_uploads/acreditacion_ingles`, con nombre UUID y metadatos
en MySQL. No hay URL pública; solo se entrega por una vista autorizada.

**P: ¿Cómo se ve que el PDF está cifrado?**
R: En disco el archivo termina en `.pdf.enc` y no empieza con `%PDF-`; al
descargarlo, la vista lo descifra y entrega un PDF normal. La prueba compara
ambos contenidos.

**P: ¿Qué pasa si rechazan la solicitud?**
R: Cambia a `rechazada` o `rechazada_academica`, se guarda el motivo, el
revisor y la fecha; no se emite resolución y queda en el historial.

**P: ¿El alumno recibe un correo?**
R: No hay notificaciones automáticas de cambios de estado; el alumno consulta
el portal. El correo configurado se usa para recuperación de contraseña.

**P: ¿Cómo sé quién autorizó?**
R: En `tramites` se guardan `revisor`, `fecha_dictamen` y `dictamen`; la
bitácora registra el cambio con el usuario de la sesión. La resolución incluye
responsable y fecha.

---

### I. Preguntas «trampa» y cómo responderlas

**P: «Entonces todo está cifrado, ¿verdad?»**
R: No. El cifrado AES cubre la resolución de Inglés. Los comprobantes y la
resolución de Traspaso están en almacenamiento privado, no cifrados. Decirlo
con precisión evita una objeción mayor.

**P: «El hash es una firma, ¿no?»**
R: No. El hash detecta cambios; la firma prueba autoría. No hay PKI ni firma
digital en el proyecto.

**P: «Si la llave está en el mismo servidor, el cifrado no sirve.»**
R: Cierto frente a un atacante con control total del servidor. El cifrado en
reposo protege discos, respaldos y accesos indebidos al almacenamiento; para
una protección más fuerte haría falta KMS/HSM y separación de funciones. Es una
limitación reconocida.

**P: «¿Por qué debería confiar en el PDF que sube el alumno?»**
R: No debe confiarse solo en él. El sistema valida formato y el personal revisa
el contenido; la autenticidad se confirma con la institución emisora. El sistema
no es un verificador de credenciales.

**P: «¿Cómo evitan que el alumno modifique la calificación antes de enviar?»**
R: No se puede impedir que altere un PDF antes de subirlo; se puede detectar que
el archivo cambió después de subido y se puede revisar contra el documento
oficial. Una solución completa requeriría credenciales verificables o firma del
emisor.

**P: «¿Qué pasa si se cae el servidor a mitad de la transacción?»**
R: MySQL revierte la transacción. El archivo puede quedar huérfano si el fallo
ocurre entre escribirlo y confirmar la base; el código limpia en errores
controlados, pero no hay un recolector de huérfanos. Es una brecha conocida.

**P: «¿Por qué no PostgreSQL?»**
R: La base recibida y el modelo documentado son MySQL; no se necesitan
características exclusivas de PostgreSQL. Cambiar de motor no aportaría valor
al alcance y añadiría migración y riesgo.

**P: «¿Por qué no usaron S3 o almacenamiento de objetos?»**
R: Para el prototipo local, el sistema de archivos privado es suficiente y
sencillo. En producción, S3 o equivalente facilitaría respaldos, cifrado y
escalabilidad; es una mejora futura.

**P: «¿La interfaz es accesible?»**
R: Hay etiquetas, foco visible, navegación por teclado, diseño responsive y
respeto a movimiento reducido. No hay certificación WCAG ni auditoría formal;
decir «accesibilidad parcial» es correcto.

**P: «¿Cómo manejan la eliminación de datos?»**
R: No hay una política de retención o borrado implementada. Los expedientes y
la bitácora se conservan; antes de producción hace falta definir plazos,
responsables y base legal.

**P: «¿Qué pasa si dos secretarias aprueban al mismo tiempo?»**
R: El bloqueo de fila serializa la decisión; la segunda ve el estado ya
cambiado y recibe 409. No hay prueba con hilos reales, así que se afirma el
diseño, no una medición de concurrencia.

---

## 4. Frases que conviene evitar

| No digas | Di |
|---|---|
| «Todo está cifrado» | «La resolución de Inglés está cifrada con AES-256-GCM; el resto usa almacenamiento privado» |
| «El hash es una firma digital» | «El hash verifica integridad; no hay firma digital ni PKI» |
| «Es completamente seguro» | «Tiene controles implementados y probados; falta pentest y despliegue seguro» |
| «Ya está en producción» | «Está preparado para despliegue; lo validado es local y con base de pruebas» |
| «Validamos con usuarios» | «Se revisaron flujos y pantallas; el estudio SUS está pendiente» |
| «Reduce el tiempo del trámite» | «Centraliza y ordena el flujo; la medición de tiempos está pendiente» |
| «Es una innovación tecnológica» | «Es una adaptación institucional con controles de trazabilidad y roles» |

---

## 5. Checklist antes de presentar

- [ ] MySQL80 encendido y `.env` con `DB_*` y `HEPHYS_RESOLUTION_KEY`.
- [ ] `python manage.py check` sin errores y migraciones al día.
- [ ] Cuentas de los cuatro roles con perfiles completos y contraseñas de demo.
- [ ] Un expediente de Inglés pendiente y uno de Traspaso pendiente.
- [ ] Un expediente ya resuelto para mostrar historial y resolución.
- [ ] Pestañas listas: login, trámites, panel de secretaría, panel de
      coordinación, panel de administración, historial del alumno.
- [ ] Capturas de respaldo por si falla la red o la base.
- [ ] Datos ficticios, no datos personales reales.
- [ ] Log de pruebas a la mano (`outputs/suite-mysql-2026-11-23.log`).
- [ ] Saber decir en una frase: «cifrado en reposo», «hash de integridad»,
      «sin firma digital», «separación de roles», «trazabilidad».

---

## 6. Mapa rápido de evidencia (por si piden «demuéstralo»)

| Tema | Archivo o prueba |
|---|---|
| Roles y permisos | `app/controllers/decoradores.py`, `tests/test_matriz_roles.py`, `docs/ROLES.md` |
| Flujo de Inglés | `app/controllers/servicios_solicitud.py` (`crear_solicitud_ingles`), `tests/test_ingles.py`, `tests/test_ingles_panel.py` |
| Cifrado de resolución | `app/controllers/resoluciones.py`, `docs/HEP-10.md` |
| Descarga protegida | `app/views/estudiante.py` (`_solicitudes_visibles`, `ver_resolucion`) |
| Traspaso y transacciones | `app/models/traspaso.py`, `app/controllers/servicios_traspaso.py`, `tests/test_traspaso.py` |
| Panel de coordinación | `app/views/coordinacion.py`, `templates/coordinacion/` |
| Bitácora | `app/models/solicitud.py` (`BitacoraTransaccional`), `app/controllers/signals.py` |
| Base de datos | `config/database.py`, `database/README.md`, migraciones 0004 y 0005 |
| Trazabilidad del tablero | `TABLERO.md`, `docs/HEP-08.md`, `docs/HEP-09.md`, `docs/HEP-10.md` |
| Pruebas y logs | `tests/`, `outputs/suite-mysql-2026-11-23.log` |
