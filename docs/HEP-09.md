# HEP-09 Solicitud de Acreditación de Inglés

Revisión del 9 de noviembre de 2026. [Tarjeta de Trello](https://trello.com/c/5wNvfB05).

Al 14 de noviembre de 2026, la tarjeta figura en **Terminados** con **4/4**
criterios marcados.

El módulo permite al alumno enviar el comprobante de acreditación y consultar
su solicitud. Reutiliza la autenticación, los roles, la entidad Solicitud y la
bitácora de la base Django. Incorpora el formulario y almacenamiento del
comprobante de Inglés. El dictamen de la secretaria corresponde a HEP-10.

## Uso

1. Iniciar sesión como alumno con perfil Estudiante.
2. Abrir Trámites Escolares y Acreditación de Inglés.
3. Adjuntar el comprobante PDF obligatorio, de hasta 5 MB y sin contraseña.
   Las observaciones son opcionales y admiten hasta 300 caracteres.
4. Enviar. Se registra en estado interno `pendiente` y se redirige a Mis
   solicitudes. No se permite otra solicitud mientras haya una en trámite.
5. Consultar el detalle y descargar el comprobante con una sesión autorizada.

La legibilidad y validez académica deben revisarse por el personal autorizado;
el analizador comprueba estructura técnica, no autenticidad de constancias.

## Implementación

| Criterio | Código y comportamiento |
|---|---|
| Formulario y CSRF | `SolicitudInglesForm`, `solicitar_ingles` y `templates/solicitud/ingles.html`; comprobante obligatorio y errores en español. |
| Validación del comprobante | `validar_archivo_pdf(..., comprobar_estructura=True)` comprueba extensión, tamaño, cabecera, final del documento y lectura de estructura y páginas mediante pdfplumber. Rechaza documentos cifrados y restablece el cursor del archivo. |
| Persistencia | `ComprobanteIngles` y migración `0004`; relación con Solicitud, nombre original, tamaño y hash. |
| Archivos privados | `crear_solicitud_ingles` genera un nombre UUID y SHA-256, guarda fuera de los estáticos y agrupa solicitud y comprobante con `transaction.atomic()`. Limpia el archivo si falla la operación. |
| Duplicados | El servicio bloquea la fila del estudiante y comprueba solicitudes en trámite dentro de la transacción. |
| Descarga protegida | `ver_comprobante_ingles` comprueba sesión, rol, ámbito y hash; devuelve 404 para expedientes ajenos o alterados, y evita caché del comprobante. |

La opción de estructura se activa en Inglés. Los lectores de los trámites
heredados conservan su comportamiento. No se requieren nuevas dependencias ni
migraciones para esta ampliación; se conserva `pdfplumber` de requirements.txt.

## Verificación

### Seguridad documentada y evidencia

Revisión de código, pruebas y configuración local del 9 de noviembre de 2026.
Las pruebas de MySQL citadas abajo corresponden a la ejecución satisfactoria
registrada en este documento; no se presentan como un pentest ni como
certificación de seguridad de todo Hephys.

| Control | Implementación comprobada | Evidencia y límite |
|---|---|---|
| Sesión y autorización | `rol_requerido` combina `login_required` y `User.rol`; solo el alumno solicita Inglés. `_solicitudes_visibles` filtra descargas por propietario o secretaría asignada; Secretaría Académica tiene acceso global autorizado. | Pruebas de sesión, rol, dueño, otro alumno y secretaria ajena. El UUID no sustituye la autorización. |
| CSRF | `CsrfViewMiddleware` y token en el formulario multipart. | `test_post_sin_csrf_se_rechaza_y_con_token_se_registra` usa un cliente con comprobación CSRF real. |
| Archivo PDF | Límite de 5 MB, extensión, cabecera, fin, catálogo y páginas analizables; rechazo de documentos cifrados en el código. | Pruebas de tamaño, extensión, cabecera falsa, truncado, cero páginas y MIME no confiable. No existe todavía una prueba específica con un PDF cifrado. El analizador no es antivirus ni elimina JavaScript o adjuntos del PDF. |
| Almacenamiento privado | Nombre UUID y carpeta `storage/secure_uploads/acreditacion_ingles`, fuera de estáticos. No existe una ruta de archivos públicos en `config/urls/__init__.py`. | La prueba verifica nombre y almacenamiento; la vista de descarga valida permisos. Debe conservarse esta separación en la configuración del servidor web y sus respaldos. |
| Integridad | SHA-256 calculado en carga y comparado antes de servir el archivo. | `test_hash_alterado_no_se_entrega`. El hash no cifra el documento ni prueba la identidad del emisor; no se implementa firma digital. |
| Privacidad en descarga | `Content-Type: application/pdf`, nombre UUID, `Cache-Control: private, no-store` y `X-Content-Type-Options: nosniff`. | La prueba de descarga del dueño verifica contenido y cabeceras. Esto no evita que un usuario autorizado guarde una copia. |
| Persistencia y rollback | ORM con parámetros, `transaction.atomic()`, relación uno a uno y limpieza del archivo al propagarse una excepción. | Pruebas de registro, fallo de almacenamiento y fallo al guardar el comprobante, con rollback de solicitud y bitácora. Una caída del proceso o un fallo al borrar archivos no está cubierto por este mecanismo. |
| Duplicados | Bloqueo del estudiante con `select_for_update()` y comprobación de solicitudes activas. | La prueba verifica envíos sucesivos. Falta un escenario dedicado con conexiones simultáneas; no se declara probado por la ejecución secuencial. |
| Auditoría | Middleware identifica al usuario; señales registran altas y cambios de estado. | Pruebas de bitácora y rollback en MySQL. Las restricciones de aplicación no vuelven la base inmutable ante una cuenta con permisos directos. |
| Texto del alumno | El formulario valida longitud; el detalle usa `json_script` y `textContent`, sin insertar las observaciones como HTML. | Comprobado por lectura de plantilla y JavaScript; no se ejecutó una prueba XSS en navegador ni un escaneo DAST. |

La parametrización del ORM no debe describirse como `EMULATE_PREPARES`
desactivado ni como preparación nativa de cada consulta: la opción pertenece
a PDO. El alcance confirmado aquí es el uso del ORM en el flujo de HEP-09,
sin construir SQL con las observaciones del alumno.

### Configuración local y despliegue

`manage.py check --deploy` detectó **cinco advertencias** con la configuración
local actual: `security.W004` (HSTS en 0), `W008` (sin redirección HTTPS),
`W012` (cookie de sesión sin Secure), `W016` (cookie CSRF sin Secure) y `W018`
(`DEBUG=True`). Son valores del entorno local revisado; no se comprobó un
servidor de producción ni se modificaron las variables de entorno.

La sesión tiene `HttpOnly=True`; las cookies de sesión y CSRF usan
`SameSite=Lax`. La cookie CSRF tiene `HttpOnly=False`, conforme a la
configuración actual. `SECURE_CONTENT_TYPE_NOSNIFF=True` y
`X_FRAME_OPTIONS=DENY` están activos.

Con `DEBUG=False`, `config/settings.py` configura cookies Secure y activa por
defecto la redirección HTTPS. Eso no verifica certificados, terminación TLS ni
cabeceras del proxy. HSTS sigue en 0 salvo configuración explícita. Tampoco
se implementan cifrado en reposo, antivirus de PDF o una PKI de firma digital.
Estos controles no se incluyen entre los criterios completados de HEP-09;
la seguridad de despliegue y evaluaciones adicionales corresponden a las
tarjetas HEP-16 a HEP-20.

### Resultados de las pruebas funcionales

Las 18 pruebas de `tests/test_ingles.py` verifican envío y persistencia con un
PDF con catálogo, página y xref reales; tamaño; documento inválido; cabecera
falsificada; documento truncado o sin páginas; extensión; MIME no confiable;
cursor del archivo; campo obligatorio; duplicados; sesión y rol; CSRF;
descarga del dueño y secretaria asignada; denegación a otro alumno o secretaria;
hash alterado; rollback con limpieza del archivo y bitácora; y fallo del
almacenamiento sin registros incompletos.

Validación del 9 de noviembre de 2026 contra **MySQL 8.0.46**:

- HEP-09: **18 pruebas correctas**, sin fallos ni omisiones (28,374 segundos).
- Suite completa: **93 pruebas correctas**, sin fallos ni omisiones
  (195,757 segundos). Incluye la comprobación de InnoDB y utf8mb4.
- `manage.py check`: sin incidencias.
- `makemigrations --check --dry-run`: sin cambios de modelos ni advertencia
  de conexión al consultar el historial.

Las corridas de pruebas utilizaron la configuración MySQL del proyecto y la
base independiente de Django, creada y eliminada por el ejecutor. Por sí
solas no aplicaron migraciones a la base habitual.

### Sincronización de la base en uso

Al corregir el error 1054 `Unknown column 'dictamen'` del formulario de Inglés,
se comprobó que la base utilizada por la página solo tenía aplicadas las
migraciones hasta `0003`. Estaban pendientes `0004` (comprobantes de Inglés)
y `0005` (dictamen, hash de resolución y tablas de Traspaso).

Se aplicaron ambas mediante `manage.py migrate --noinput`, sin operaciones
de eliminación en el plan. `migrate --check` confirmó que no quedaron
migraciones pendientes. La inspección de las tablas de los modelos actuales
no encontró tablas ni columnas faltantes. El formulario respondió 200 al
renderizarse con un alumno existente mediante una comprobación de solo
lectura en la base habitual, sin crear una solicitud ni modificar su cuenta.

Después de esta corrección, las 18 pruebas de HEP-09 volvieron a pasar en
MySQL en una base separada (28,161 segundos), incluido el envío con
persistencia del comprobante y la descarga autorizada. No se registró un
dictamen académico ni se alteró el estado de Trello.

La validación anterior con SQLite temporal había dado 92 pruebas correctas
y una omitida, específica de MySQL. La ejecución MySQL anterior no pudo
comenzar porque el servicio estaba detenido; tras activarlo el usuario se
completaron las comprobaciones anteriores.

Para reproducir la validación:

```powershell
.\venv\Scripts\python.exe manage.py test tests.test_ingles --noinput
.\venv\Scripts\python.exe manage.py test --noinput
```

Django utilizará una base independiente de pruebas. Esta suite comprueba las
operaciones y el rollback sobre MySQL; no incluye una prueba dedicada de
solicitudes concurrentes. Esa evaluación y la aprobación de los criterios
académicos siguen siendo independientes. Esta revisión no modificó el estado
de la tarjeta ni registró aprobación académica o despliegue.
