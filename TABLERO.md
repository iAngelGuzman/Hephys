# Trazabilidad del tablero HEPHYS

Este documento conecta cada tarjeta del tablero de Trello con el estado real
del repositorio. Sirve para que ninguna tarjeta se marque como terminada sin
evidencia y para que el README, la guía de desarrollo y el esquema MySQL no
afirmen funciones que todavía no existen.

- **Tablero:** <https://trello.com/b/xavq6Elk>
- **Corte de Trello:** 14 de noviembre de 2026. 28 tarjetas HEP: 4 en Terminados, 3 en listas históricas, 2 en En Revisión y 19 en Tareas.
- **Próximos vencimientos:** [HEP-10](https://trello.com/c/OM46EizH) el 20 de noviembre, [HEP-11](https://trello.com/c/Ok9c2HSb) el 27 de noviembre y [HEP-12](https://trello.com/c/SNNvJR9H) el 11 de diciembre.
- **Validación de HEP-08:** 10 de noviembre de 2026: 36 pruebas correctas sobre MySQL, incluidas coordinación, permisos, persistencia, rollback y bitácora; diez vistas con cuentas existentes respondieron 200 y no hay migraciones pendientes. Registro individual en [`outputs/HEP-08-pruebas-2026-11-10.log`](outputs/HEP-08-pruebas-2026-11-10.log).
- **Última validación:** 23 de noviembre de 2026. Pasaron 128 pruebas en una base de pruebas de MySQL 8.0.46. El esquema de la base habitual tiene 21 tablas InnoDB y está al día en migraciones. Evidencia en [`outputs/suite-mysql-2026-11-23.log`](outputs/suite-mysql-2026-11-23.log) y [`docs/HEP-10.md`](docs/HEP-10.md).
- **Fuente de verdad del código:** este repositorio.
- **Fuente de verdad del plan:** el tablero de Trello.

## Cómo leer los estados

| Símbolo | Significado |
|---|---|
| ✅ | Implementado en el repositorio y con evidencia verificable (código, prueba o documento). |
| 🟡 | Parcial: existe una parte en la base heredada, pero falta alcance, evidencia o una corrección documental. |
| ⬜ | Planeado: no existe código ni tabla en esta versión. |
| 📄 | Entregable académico: vive fuera del repositorio (manuscrito, anexos, presentación). |

> Un ✅ significa que el código o el documento existe, **no** que la tarjeta
> tenga aprobación académica. La entrega de un documento tampoco equivale a su
> visto bueno.

## Resumen por lista

| Lista del tablero | Tarjetas | Lectura para el proyecto |
|---|---|---|
| **Terminados** | HEP-05, HEP-06, HEP-08, HEP-09 | Persistencia, modelo de datos, arquitectura y roles, y solicitud de Inglés. HEP-08 y HEP-09 tienen sus listas de verificación completas. |
| **Agosto y Septiembre** | HEP-01 en Agosto, HEP-02 y HEP-03 en Septiembre | Diagnóstico, flujos, historias de usuario y casos de abuso. |
| **En Revisión** | HEP-04, HEP-07 | Capítulos 1 y 2 de la tesis. |
| **En Proceso** | Sin tarjetas HEP | HEP-10 es la primera tarjeta de Tareas por fecha de vencimiento. |
| **Tareas** | HEP-10 a HEP-28 | Fases 3, 4 y 5. Incluye el panel de Inglés, Traspaso, seguridad, pruebas, usabilidad, despliegue, documentación y cierre de tesis. |

## Matriz tarjeta por tarjeta

### Fase 1 y 2: diagnóstico, flujos y requerimientos

| Tarjeta | Lista | Estado real | Evidencia en el proyecto | Brecha o siguiente paso |
|---|---|---|---|---|
| **[HEP-01] Auditar prototipo previo y brechas de seguridad en almacenamiento local** | Agosto | 🟡 | El README y la guía distinguen el prototipo React de la base Django recibida. | Vincular el informe de auditoría y la versión comparada. |
| **[HEP-02] Mapear flujos operativos para Acreditación de Inglés y Traspaso de Asignaturas** | Septiembre | ✅ | Flujos de Inglés y Traspaso documentados en Semana 3 y 4. Los dos módulos tienen implementación en el repositorio. | Confirmar criterios académicos con los responsables. |
| **[HEP-03] Formular Historias de Usuario y Casos de Abuso para nuevos módulos** | Septiembre | ✅ | Historia de Usuario y Casos de Abuso documentados en los archivos de apoyo de Semanas corregidas. | Vincular los escenarios con sus pruebas al preparar la evidencia de tesis. |
| **[HEP-04] Entregar Avance 1: Capítulo 1 - Introducción** | En Revisión | 📄 | El alcance del README es coherente con el capítulo. | Documento externo. Mantener separadas entrega, observaciones y aprobación. |
| **[HEP-05] Requerimientos Técnicos e Interfaz con Base de Datos** | Terminados | ✅ | Django ORM y mysqlclient en `config/database.py`. Pruebas de conexión, persistencia y rollback. | Vincular la evidencia técnica a la tarjeta. |
| **[HEP-06] Diseño del Modelo Relacional en MySQL** | Terminados | ✅ | 21 tablas InnoDB comprobadas en MySQL 8.0.46. Las migraciones 0004 y 0005 agregan comprobantes, dictámenes, resoluciones y Traspaso. | El volcado de referencia `database/hephys_db.sql` conserva el esquema previo a la migración 0005. |
| **[HEP-07] Segunda Entrega: Capítulo 2 - Marco Teórico y Estado del Arte** | En Revisión | 📄 | La guía y el README describen la arquitectura real que sustenta el capítulo. | Documento externo. El checklist está sin marcar; no confundir "entregado" con "aprobado". |

### Fase 3: arquitectura, módulos nuevos y capítulo 3

| Tarjeta | Lista | Estado real | Evidencia en el proyecto | Brecha o siguiente paso |
|---|---|---|---|---|
| **[HEP-08] Revisión y adaptación de arquitectura Django, ORM sobre MySQL y control de acceso por roles** | Terminados | ✅ | Arquitectura Django, cuatro roles, filtros por ámbito y bitácora. 36 pruebas dirigidas en MySQL y 8/8 puntos marcados en Trello. | Evidencia en [docs/HEP-08.md](docs/HEP-08.md). |
| **[HEP-09] Módulo Inglés: Formularios de solicitud y carga segura de comprobantes** | Terminados | ✅ | Formulario de Inglés, comprobante PDF válido de hasta 5 MB, almacenamiento privado, UUID, SHA-256 y descarga autorizada. | 4/4 puntos marcados en Trello. Evidencia en [docs/HEP-09.md](docs/HEP-09.md). |
| **[HEP-10] Módulo Inglés: Panel de validación para secretarios y generación encriptada** | Tareas | 🟡 | Panel de dictamen de la Secretaría Académica, historial, bitácora y resolución PDF cifrada en reposo con AES-256-GCM (`.pdf.enc`, nonce de 12 bytes y AAD = id de la solicitud), SHA-256 del PDF en claro y descarga privada que descifra y verifica. Una aprobación repetida conserva el PDF. | Vence el 20 de noviembre. La checklist «Criterios de aceptación pendientes» de Trello está vacía; no hay criterios cargados. Decisión registrada: cifrado simétrico en reposo; **no** hay firma digital porque no existe PKI institucional. Falta marcar los criterios en Trello. |
| **[HEP-11] Tercera entrega: Capítulo 3 - Descripción de la propuesta** | Tareas | 📄 | El README y ESTRUCTURA.md documentan la arquitectura que debe reflejar el capítulo 3. | Vence el 27 de noviembre. Integrar diagramas y flujos, versionar el capítulo y registrar la entrega. |
| **[HEP-12] Módulo Traspaso: Modelado de equivalencias y transacciones ACID en MySQL** | Tareas | 🟡 | Los modelos `Traspaso` y `DetalleTraspaso` agrupan el expediente y materias. Las pruebas cubren creación, duplicados, restricciones y rollback. | Vence el 11 de diciembre. Confirmar reglas académicas de equivalencia y vincular el diagrama y las pruebas. La checklist «Criterios de aceptación pendientes» de Trello está vacía; no hay criterios cargados. |
| **[HEP-13] Módulo Traspaso: Panel de gestión, validación para coordinación y secretaría académica** | Tareas | 🟡 | Panel de coordinación, revisión de equivalencias y resolución final de Secretaría Académica. Pruebas de permisos y transiciones en `tests/test_traspaso.py`. | Confirmar la matriz de permisos y transiciones con los responsables académicos. La checklist «Criterios de aceptación pendientes» de Trello está vacía; no hay criterios cargados. |
| **[HEP-14] Informe de resultados y estatus actual de los estudiantes inscritos** | Tareas | ⬜ | No existe consulta ni reporte de resultados. | Definir población, periodo, fuente y estados; usar ORM filtrado por permisos y distinguir estudiantes de solicitudes. Depende de HEP-09, HEP-10, HEP-12 y HEP-13. |
| **[HEP-15] Módulo Traspaso: Trazabilidad de estatus y controles contra referencias directas inseguras** | Tareas | 🟡 | Bitácora de cambios de estado, filtros de ámbito y descarga protegida de la resolución. Las pruebas cubren acceso ajeno y archivo alterado. | Vincular los resultados al checklist y verificar el alcance de todos los expedientes. La checklist «Criterios de aceptación pendientes» de Trello está vacía; no hay criterios cargados. |

### Fase 3: seguridad

| Tarjeta | Lista | Estado real | Evidencia en el proyecto | Brecha o siguiente paso |
|---|---|---|---|---|
| **[HEP-16] Cifrado en reposo, transporte TLS y cookies de sesión** | Tareas | 🟡 | `config/settings.py`: `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`, `SECURE_PROXY_SSL_HEADER`; secretos en `.env`. La resolución de Inglés se cifra con AES-256-GCM y su clave vive en `HEPHYS_RESOLUTION_KEY`. | El cifrado cubre solo la resolución de Inglés; la resolución de Traspaso y los comprobantes subidos usan almacenamiento privado sin cifrado. Faltan gestión y rotación de claves, cifrado de la base y verificación de TLS en un despliegue real. |
| **[HEP-17] Protección CSRF en formularios y mitigación XSS en Django** | Tareas | 🟡 | `CsrfViewMiddleware` activo; las plantillas que envían formularios incluyen `{% csrf_token %}`; no se encontraron usos de `\|safe` ni `mark_safe`. | Falta una revisión XSS documentada y pruebas específicas. El token CSRF no previene XSS. |
| **[HEP-18] SAST y DAST (OWASP Top 10)** | Tareas | ⬜ | Solo existen pruebas automatizadas de Django (`python manage.py test`). | Configurar herramientas SAST/DAST, documentar versiones y alcance, ejecutarlas sobre un entorno autorizado y conservar informes ligados al commit evaluado. |

### Fase 4: pruebas, usabilidad y medición

| Tarjeta | Lista | Estado real | Evidencia en el proyecto | Brecha o siguiente paso |
|---|---|---|---|---|
| **[HEP-19] Pruebas de penetración (SQL, bypass de roles e inyección de archivos)** | Tareas | ⬜ | Hay pruebas funcionales y de estructura, pero no un informe de pentest. | Preparar alcance, cuentas y datos de prueba; ejecutar inyección SQL, evasión de permisos y archivos inválidos; documentar hallazgos reproducibles. |
| **[HEP-20] Auditoría de integridad transaccional, concurrencia y bitácora** | Tareas | 🟡 | Inglés y Traspaso tienen pruebas de rollback. La bitácora registra los cambios de estado y los servicios usan bloqueos de filas. | Falta ejecutar pruebas de concurrencia y elaborar el informe de auditoría. |
| **[HEP-21] Pruebas de usabilidad (SUS) con estudiantes y personal de la FEI** | Tareas | ⬜ | No hay protocolo, cuestionario ni resultados SUS. | Definir protocolo, tareas, participantes y consentimiento; aplicar piloto y calcular resultados verificables. |
| **[HEP-22] Medición comparativa de tiempos del flujo web frente al presencial** | Tareas | ⬜ | No hay métricas ni muestras de tiempos. | Definir inicio, fin, esperas y actividades equivalentes; recopilar datos anonimizados y reportar medidas y limitaciones sin atribuir causalidad. |

### Fase 5: correcciones, despliegue, documentación y cierre

| Tarjeta | Lista | Estado real | Evidencia en el proyecto | Brecha o siguiente paso |
|---|---|---|---|---|
| **[HEP-23] Corrección de incidencias de seguridad y refactorización Python/Django** | Tareas | ⬜ | Existen pruebas y una estructura de capas, pero no un registro de hallazgos corregidos. | Priorizar incidencias con evidencia, implementar correcciones, agregar pruebas de regresión y conservar la trazabilidad hallazgo-solución. |
| **[HEP-24] Conexión segura con base definitiva y despliegue HTTPS** | Tareas | 🟡 | README con instrucciones de Render, `/health`, `gunicorn`, WhiteNoise y configuración de producción. | No hay evidencia de un despliegue autorizado ni de respaldo, restauración y reversión probados. |
| **[HEP-25] Diccionario de datos MySQL, especificación de endpoints y manuales de operación** | Tareas | 🟡 | `README.md`, `ESTRUCTURA.md`, `database/README.md`, `postman/README.md` y `TABLERO.md`. | Falta el diccionario columna por columna, la especificación de rutas con métodos/permisos/respuestas y los manuales por rol con capturas vigentes. |
| **[HEP-26] Redacción de capítulos: arquitectura, módulos y resultados** | Tareas | 📄 | El repositorio aporta la arquitectura y las pruebas que sustentan el capítulo. | Documento externo. Integrar resultados verificables y separar hipótesis, resultados y trabajo futuro. |
| **[HEP-27] Revisión con directoras y visto bueno formal** | Tareas | 📄 | No aplica al código. | Documento externo. El visto bueno solo se registra cuando se recibe. |
| **[HEP-28] Presentación en seminario, difusión y entrega final** | Tareas | 📄 | No aplica al código. | Documento externo. Revisar atribuciones, datos sensibles y autorizaciones antes de publicar. |

## Acerca de

| Tarjeta | Correspondencia en el proyecto |
|---|---|
| **¿Qué es Hephys?** | Introducción del `README.md`: sistema web para automatizar trámites de la FEI. |
| **Nombre, Logotipo y Slogan** | Sección "Nombre y significado" del `README.md`: Hephaestus + system, pergamino y pluma, eslogan "Todos tus trámites, en un solo sistema". |
| **Cronograma** | Enlace externo del tablero: <https://1drv.ms/x/c/b92153abda74812e/IQCtUQSWbyZmR5iWzvTEaESBAeQK66kBuUvmanJQWFvLdxQ?e=WICnRO>. Las fechas del tablero son el plan; el repositorio no las duplica. |

## Cambios documentados hasta el 23 de noviembre

- El 6 de noviembre, HEP-05 y HEP-06 se ajustaron a Django ORM y MySQL. Las migraciones 0004 y 0005 incorporaron después comprobantes de Inglés, campos de resolución y el esquema de Traspaso.
- El 10 de noviembre se registraron 36 pruebas de HEP-08. En ese momento Trello mostraba seis de ocho verificaciones. El 14 de noviembre la tarjeta figura en Terminados con los ocho puntos marcados.
- HEP-09 pasó de En Revisión a Terminados. Su checklist tiene cuatro puntos marcados.
- HEP-10, HEP-12, HEP-13 y HEP-15 tienen código y pruebas. Siguen en Tareas; el 23 de noviembre se agregó a cada tarjeta un comentario con la evidencia y el resultado de la corrida completa (128 pruebas). La checklist de criterios sigue vacía.
- Los capítulos 1 y 2 figuran En Revisión. El capítulo 3 es la siguiente entrega académica.

## Reglas para mantener la trazabilidad

1. **Una tarjeta no se cierra sin evidencia.** Enlaza el archivo, la prueba, el
   commit o el documento que demuestra el criterio de aceptación.
2. **No mezcles base heredada con aportación propia.** Si una función ya venía
   en la base Django, dilo; no la presentes como desarrollo nuevo.
3. **No crees tablas "de muestra".** Si un módulo no tiene flujo, no debe tener
   tabla. Primero el modelo y la migración, después la documentación.
4. **Mantén sincronizados** `README.md`, `GUIA_DESARROLLO.md`, `TABLERO.md` y
   `database/README.md` cada vez que una tarjeta cambie de estado o se agregue
   un módulo.
5. **Separa entrega, revisión y aprobación.** Son estados distintos, sobre todo
   en HEP-04, HEP-07, HEP-11, HEP-26, HEP-27 y HEP-28.
