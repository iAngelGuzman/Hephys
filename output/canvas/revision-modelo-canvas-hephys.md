# Revisión del modelo Canvas de Hephys

Revisión del 18 de noviembre de 2026 sobre los 30 puntos del JSON proporcionado. Se contrastaron la documentación y el código del proyecto local. Esta revisión comprueba correspondencia con la implementación y el alcance documentado. Las pruebas de ejecución citadas pertenecen a los registros existentes.

El Canvas corresponde al propósito general de Hephys. Requiere precisar el alcance de los trámites, el estado de las notificaciones y los recursos de operación. También requiere destacar el enfoque de seguridad indicado por el autor.

## Revisión de los 30 puntos originales

La numeración de cada punto corresponde a su posición dentro del bloque original.

| Bloque | Punto | Evaluación | Evidencia y ajuste |
|---|---|---|---|
| Socios clave | 1. Dirección de la facultad | Propuesto | Es una participación institucional pertinente. La documentación revisada no acredita un piloto autorizado ni una asignación institucional de responsables. Mantener como interlocutora prevista. [Alcance][alcance] |
| Socios clave | 2. Secretarías y coordinación | Propuesto como alianza | Las áreas corresponden a los roles implementados. Su participación formal en validación de requisitos debe acordarse. Presentarlas como áreas usuarias. [Roles][roles] |
| Socios clave | 3. Área de TI de la UV | Propuesto | La redacción original ya la presenta como posible apoyo. Conservar esa condición. La evidencia de despliegue y restauración queda pendiente. [Despliegue][tablero] |
| Actividades clave | 1. Documentar requisitos y plazos | Parcial | Existen reglas, formularios y documentos técnicos. Conviene incluir responsabilidades y controles de seguridad. Los plazos institucionales requieren validación de la facultad. [Documentación][alcance] |
| Actividades clave | 2. Probar inglés, traspaso y horarios en el piloto | Previsto | Inglés y traspaso tienen flujos implementados. Horarios tiene gestión administrativa. La aplicación del piloto y su evaluación quedan por realizar. [Flujos][tramites], [Horarios][administracion], [Evaluación][tablero] |
| Actividades clave | 3. Permisos, capacitación y correcciones | Parcial | Los permisos están implementados. La capacitación y el registro de incidencias de un piloto requieren evidencia posterior. Destacar las pruebas de autorización y propiedad. [Control de acceso][decoradores], [Trabajo pendiente][tablero] |
| Recursos clave | 1. Django y MySQL | Respaldado | Coincide con la arquitectura y las dependencias documentadas. Puede añadirse Python. [Tecnologías][alcance] |
| Recursos clave | 2. Servidor, almacenamiento y respaldos | Parcial | El proyecto dispone de almacenamiento privado y configuración de despliegue. Los respaldos y la restauración operativos requieren planificación y comprobación. [Archivos][ingles], [Operación][tablero] |
| Recursos clave | 3. Personal, roles y guías | Parcial | Los cuatro roles están implementados y hay documentación técnica. Los manuales de operación por rol y la asignación del personal institucional continúan pendientes. [Roles][roles], [Manuales][tablero] |
| Propuesta de valor | 1. Digitalizar los trámites | Respaldado con alcance | Es el propósito de Hephys. Precisar que los flujos completos actuales son inglés y traspaso. [Alcance funcional][alcance] |
| Propuesta de valor | 2. Consultar requisitos, entregar documentos y obtener resultados | Respaldado con alcance | Se cumple en los flujos implementados mediante formularios, revisión y resoluciones. Evitar extenderlo a todos los trámites del catálogo. [Formularios][tramites], [Descargas][descargas] |
| Propuesta de valor | 3. Acceso del personal autorizado al expediente | Respaldado | La consulta se filtra por rol, propietario y ámbito de la secretaría o del trámite. Añadirlo expresamente para reflejar el enfoque de seguridad. [Autorización][descargas] |
| Propuesta de valor | 4. Reducir traslados y trabajo duplicado | Beneficio esperado | Es un objetivo razonable del proyecto. La medición comparativa de tiempos y la evaluación de uso todavía requieren evidencia. Redactar como reducción esperada. [Medición][tablero] |
| Relaciones con clientes | 1. Autoservicio | Respaldado con alcance | El alumno puede presentar los trámites implementados y consultar su historial y resultados. Renombrar el bloque como relación con usuarios. [Flujos][tramites], [Seguimiento][descargas] |
| Relaciones con clientes | 2. Acompañamiento del personal | Previsto | La revisión y el dictamen existen. La orientación al usuario debe presentarse como práctica prevista de atención, pendiente de acordar con el personal. [Dictamen][dictamen] |
| Relaciones con clientes | 3. Guías y capacitación inicial | Previsto | Los manuales por rol y la capacitación no cuentan con evidencia de entrega y ejecución en la documentación revisada. [Manuales][tablero] |
| Relaciones con clientes | 4. Dudas y observaciones del piloto | Previsto | Corresponde a la evaluación de uso pendiente. Conservar como actividad futura de adopción. [Evaluación de uso][tablero] |
| Canales | 1. Portal para solicitudes, horarios y resoluciones | Parcial | Las solicitudes y resoluciones están implementadas. La gestión de horarios está en el panel de Secretaría Académica. La revisión no encontró una pantalla de consulta general de horarios para el alumno. Precisar el canal por función y rol. [Rutas y menú][navegacion], [Horarios][administracion] |
| Canales | 2. Notificaciones de cambios de estado | Sin respaldo suficiente | No se localizaron modelo, rutas ni flujo de notificaciones automáticas. Existen mensajes de operación de Django y consulta del estado en los paneles. Sustituir por consulta de solicitudes e historial. [Mensajes][mensajes], [Bitácora][signals] |
| Canales | 3. Sitio y correo institucional | Previsto | Son canales posibles de difusión. La documentación revisada no acredita una campaña, publicación o integración institucional activa. Mantener como difusión prevista. [Despliegue][tablero] |
| Segmentos de clientes | 1. Estudiantes | Respaldado | Corresponde al rol alumno. Renombrar el bloque como segmentos de usuarios. [Roles][roles] |
| Segmentos de clientes | 2. Secretarías de grupo | Respaldado | La revisión y consulta se restringen a los alumnos asignados a cada secretaría. Precisar ese ámbito. [Autorización][descargas] |
| Segmentos de clientes | 3. Coordinación Académica | Respaldado | El rol atiende expedientes de traspaso y dictamina equivalencias. [Roles][roles], [Matriz de comprobación][seguridad] |
| Segmentos de clientes | 4. Secretaría Académica | Respaldado | Corresponde al rol administrador, con configuración académica, control de cuentas y resolución de trámites. [Roles][roles], [Panel administrativo][administracion] |
| Estructura de costos | 1. Preparación y capacitación | Categoría prevista | Son rubros pertinentes para presupuestar la implementación. El archivo no aporta cotizaciones, cantidades ni comprobantes de gasto. Presentarlos como categorías de costos. |
| Estructura de costos | 2. Alojamiento, respaldos y soporte | Categoría prevista | Son necesidades de operación. Deben presupuestarse y acordarse sus responsables. [Operación][tablero] |
| Estructura de costos | 3. Actualizaciones y personal | Categoría prevista | Corresponde al mantenimiento del sistema. Añadir las evaluaciones y correcciones de seguridad por presupuestar. [Seguridad y mantenimiento][tablero] |
| Fuentes de ingresos | 1. Presupuesto institucional | Previsto | La frase indica correctamente que está sujeto a autorización. El bloque describe financiamiento del proyecto. Renombrarlo como financiamiento previsto. |
| Fuentes de ingresos | 2. Recursos recurrentes | Previsto | Es una necesidad de sostenimiento. Los responsables y montos requieren definición institucional. Incluir soporte, mantenimiento y seguridad. |
| Fuentes de ingresos | 3. Comparar indicadores del piloto | Reubicar | Los indicadores evalúan el proyecto. Ubicar su planeación en actividades clave y su beneficio esperado en propuesta de valor. [Medición][tablero] |

## Seguridad incorporada a la copia corregida

- Autenticación y permisos para los cuatro roles.
- Restricción del acceso por propietario y ámbito autorizado.
- Almacenamiento privado de documentos.
- Validación técnica de los PDF de acreditación de inglés.
- Verificación SHA-256 de comprobantes y resoluciones protegidos.
- Bitácora de cambios y operaciones transaccionales.
- Pruebas automatizadas de autorización, propiedad, integridad y reversión.

La redacción se ajusta al alcance documentado de estos controles. Las evaluaciones de producción, el cifrado en reposo, las pruebas SAST/DAST y el pentest figuran como trabajo pendiente en la documentación del proyecto.

## Archivo corregido

La copia conserva la versión del formato, el diseño y los nueve identificadores de bloque del JSON original. Actualiza los textos y los títulos de usuarios y financiamiento para reflejar la operación institucional y el enfoque de seguridad.

[alcance]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/README.md>
[roles]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/models/usuario.py>
[tablero]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/TABLERO.md>
[tramites]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/views/tramites.py>
[administracion]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/views/administracion.py>
[decoradores]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/controllers/decoradores.py>
[ingles]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/docs/HEP-09.md>
[descargas]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/views/estudiante.py>
[dictamen]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/docs/HEP-10.md>
[navegacion]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/navegacion.py>
[mensajes]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/templates/componentes/mensajes.html>
[signals]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/app/controllers/signals.py>
[seguridad]: <C:/Users/JoseANG3L/Desktop/UV/Semestre 7/Proyecto Integrador/Hephys/Pagina Web/Hephys/docs/HEP-08.md>
