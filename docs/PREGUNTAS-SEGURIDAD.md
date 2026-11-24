# Preguntas de seguridad para la presentación

Guía enfocada en la defensa de **Proyecta TI**. Cada respuesta está verificada
contra el código del repositorio; las limitaciones se dicen de forma explícita.

> **Regla de oro:** distingue siempre tres cosas que suenan parecido pero no lo
> son: **control implementado**, **prueba ejecutada** y **afirmación de
> seguridad**. Un prototipo puede tener lo primero y lo segundo sin ser
> “completamente seguro”.

---

## 1. Discurso de 45 segundos

> La seguridad de Hephys se apoya en cuatro decisiones: **el servidor decide**,
> no la interfaz; **cada quien ve solo lo suyo**; **los documentos no son
> públicos**; y **toda decisión queda registrada**. La autorización usa el rol
> y el ámbito del usuario, no botones ocultos. Los archivos viven fuera de la
> carpeta pública y se entregan solo por vistas que comprueban rol y propiedad.
> La resolución de Inglés se cifra en reposo con AES-256-GCM y se verifica con
> SHA-256 al descargarla. Los cambios de estado usan transacciones y bloqueo de
> fila, y la bitácora se escribe en la misma transacción. Lo que **no** tenemos
> todavía es firma digital, MFA, pentest ni despliegue institucional; eso lo
> digo antes de que me lo pregunten.

---

## 2. Modelo de amenazas en una tabla

| Activo | Quién podría atacarlo | Amenaza | Control actual | Límite reconocido |
|---|---|---|---|---|
| Credenciales | Externo | Fuerza bruta, credential stuffing | Límite 5 por usuario+IP, 20 por usuario, bloqueo 15 min, 429 | Sin MFA ni límite global por IP |
| Sesión | Externo en la red | Robo de cookie | HTTPS en producción, cookies `Secure`, `HttpOnly`, `SameSite=Lax` | Sin revocación central de sesiones |
| Expedientes | Alumno curioso | IDOR cambiando el id | Filtro por propietario/ámbito + `get_object_or_404` (404) | Depende de que toda vista nueva use el filtro |
| Documentos | Externo / insider | Descarga no autorizada | Almacenamiento privado + vista con rol y propiedad + `no-store` | Sin cifrado para comprobantes y resolución de Traspaso |
| Resolución de Inglés | Insider con disco/backup | Lectura en reposo | AES-256-GCM, nonce 12 bytes, AAD = id, SHA-256 | La clave vive en el mismo servidor |
| Bitácora | Insider con BD | Alteración o borrado | Append-only en la app, FK `PROTECT`, misma transacción | No es inmutable a nivel MySQL |
| Base de datos | Externo | Inyección SQL | ORM parametrizado; único SQL crudo es `SELECT 1` | Sin SAST/DAST formal |
| Formularios | Externo | CSRF / XSS | `CsrfViewMiddleware`, tokens, autoescape, sin `\|safe` | Sin prueba XSS en navegador |
| Clave AES | Operador | Pérdida o filtración | `.env` fuera de git, 32 bytes | Sin KMS/HSM ni rotación automatizada |

---

## 3. Preguntas por bloque

### A. Autenticación y sesiones

**P: ¿Cómo se autentican los usuarios?**
R: Con el sistema de Django. El alumno entra con su matrícula (sin distinguir
mayúsculas) y el personal con su nombre de usuario. La contraseña se verifica
contra el hash almacenado; no se guarda en claro en ningún lado. El hasher es
PBKDF2, el predeterminado de Django.

**P: ¿Qué pasa si alguien intenta adivinar contraseñas?**
R: Se cuentan dos cosas en la caché compartida: **5 fallos por usuario + IP** y
**20 fallos por usuario desde cualquier IP**. El bloqueo dura **15 minutos** y
la respuesta es **429**. La caché está en la base, así que todos los procesos de
Gunicorn comparten el conteo.

**P: ¿Por qué dos límites y no uno?**
R: El de usuario+IP evita que alguien bloquee a otra persona desde su propia
computadora con solo escribir su matrícula. El de usuario, más alto, protege
aunque el atacante cambie de IP o falsifique encabezados. Es un equilibrio
entre seguridad y disponibilidad.

**P: ¿La IP es confiable?**
R: **No del todo, y por eso existe el segundo límite.** El código usa
`CF-Connecting-IP` porque el despliegue previsto está detrás de Cloudflare; si
se desplegara sin ese proxy, ese encabezado podría falsificarse. El límite por
usuario sigue funcionando. En producción habría que fijar el proxy o usar
`REMOTE_ADDR`.

**P: ¿Hay protección contra *password spraying*?**
R: Parcial. El límite por usuario+IP permite pocos intentos por cuenta, pero
**no hay un límite global por IP**, así que un atacante podría probar muchas
cuentas con pocas contraseñas. Es una mejora pendiente y conviene decirla.

**P: ¿Cómo se protege la sesión?**
R: En producción la cookie de sesión es `Secure`, `HttpOnly` y `SameSite=Lax`;
Django cambia el identificador de sesión al iniciar sesión, lo que mitiga la
fijación de sesión. La duración es la predeterminada de Django: **2 semanas**.
No hay cierre por inactividad ni control de sesiones concurrentes.

**P: ¿El “recordar usuario” guarda la contraseña?**
R: No. Guarda solo la matrícula en una cookie **firmada** (no se puede alterar
sin la `SECRET_KEY`), con `HttpOnly`, `SameSite=Lax`, vigencia de 30 días y
limitada a la ruta del login. La contraseña nunca se guarda.

**P: ¿Cómo funciona “Olvidé mi contraseña”?**
R: Se pide matrícula/usuario **y** correo registrado; el enlace es de un solo
uso y vence en **30 minutos**. La respuesta es siempre la misma para no revelar
si la cuenta existe. Además hay límite de **10 solicitudes por IP cada 15
minutos** y **una por cuenta por minuto**.

**P: ¿Hay autenticación de dos factores?**
R: **No.** No hay MFA ni verificación institucional de identidad. Es una
limitación del prototipo, no un olvido: para producción se necesitaría integrar
el directorio institucional o un segundo factor.

**P: ¿El registro de alumnos verifica que la persona sea quien dice?**
R: **No.** El registro es abierto y solo valida formato de matrícula y que no
exista otra cuenta con ella. Un tercero podría registrarse con una matrícula
aún no usada. No obtiene datos de otros, pero la identidad no está verificada.
En producción debe pasar por un alta institucional.

**P: ¿Cómo se cierra sesión?**
R: Con un formulario **POST** que incluye CSRF; Django 6 rechaza el cierre por
GET, lo que evita el *logout CSRF*.

---

### B. Autorización y control de acceso

**P: ¿Cómo se decide qué puede hacer cada usuario?**
R: Con el campo `rol` de `usuarios` y el decorador `@rol_requerido`, que exige
sesión y comprueba el rol **en el servidor** antes de ejecutar la vista. No se
usan grupos ni permisos individuales de Django.

**P: ¿Ocultar un botón es la seguridad?**
R: No. Ocultar un botón es solo interfaz. Aunque alguien escriba la URL directa
o envíe un POST a mano, el servidor vuelve a comprobar el rol y responde
**403**. La matriz 4 roles × 4 paneles está probada: 4 accesos propios y 12
ajenos rechazados.

**P: ¿Cómo evitan que un alumno vea el expediente de otro (IDOR)?**
R: Ninguna vista busca por el id de la URL sin filtrar. Primero se construye el
conjunto visible: el alumno solo lo suyo, la secretaría solo sus alumnos,
coordinación solo Traspaso y la Secretaría Académica todo. Después se usa
`get_object_or_404`. Un id ajeno devuelve **404**, no 403, para no confirmar que
existe.

**P: ¿Por qué 404 y no 403?**
R: Porque un 403 confirma “existe pero no es tuyo”. El 404 no revela la
existencia del expediente. Es una decisión deliberada de privacidad.

**P: ¿Quién dictamina Inglés y por qué?**
R: La **Secretaría Académica**. La secretaría de grupo puede consultar el
comprobante de sus alumnos, pero sus rutas de aprobación y rechazo excluyen
Inglés. Es **separación de funciones**: quien revisa no es quien autoriza.

**P: ¿Coordinación puede ver altas o bajas?**
R: No. Su consulta está limitada a `tipo_tramite = TRASPASO`; cualquier otro
expediente le responde 404. Está probado con un expediente de otro tipo.

**P: ¿Qué impide que un usuario cambie su propio rol?**
R: El rol no se acepta desde un formulario de perfil. Solo la Secretaría
Académica lo asigna desde el control de usuarios, y hay una prueba que intenta
la elevación de rol y verifica que no ocurre.

**P: ¿La autorización está en el cliente?**
R: No. Las plantillas pueden esconder enlaces, pero la decisión real está en
las vistas y en las consultas. El cliente nunca es la última línea.

---

### C. Entrada, formularios y aplicaciones web

**P: ¿Cómo previenen inyección SQL?**
R: Usando el ORM de Django, que envía valores parametrizados y no concatena
datos del usuario. El único SQL crudo del proyecto es `SELECT 1` en `/health`,
sin datos externos. No hay `RawSQL` ni `cursor.execute` con interpolación.
`EMULATE_PREPARES` es una opción de PDO, no de esta configuración.

**P: ¿Cómo previenen XSS?**
R: Las plantillas de Django escapan la salida por defecto; no se usa `|safe` ni
`mark_safe`, y no hay inserción de HTML sin escapar. La limitación es que **no
hay una prueba XSS en navegador ni un DAST**; la afirmación es de diseño y
revisión, no de explotación.

**P: ¿Cómo previenen CSRF?**
R: `CsrfViewMiddleware` está activo, todos los formularios incluyen
`{% csrf_token %}` y las acciones sensibles son POST. El token CSRF no es
`HttpOnly` por diseño de Django, pero sí `SameSite=Lax` y `Secure` en
producción.

**P: ¿Pueden manipular el folio o el estado desde el formulario?**
R: No. El folio se genera en el servidor con `secrets` y formato
`HPH-AAAAMMDD-XXXXXXXX`; es único en la base. El estado lo cambian servicios
del servidor, no un campo editable del formulario. Los formularios declaran
campos explícitos, así que no hay asignación masiva arbitraria.

**P: ¿Hay redirecciones abiertas?**
R: El parámetro `next` solo se acepta si apunta al mismo sitio, usando
`url_has_allowed_host_and_scheme` con `allowed_hosts` y `require_https`. Si no,
se ignora y se manda al panel del rol.

**P: ¿Validan el tamaño y tipo de archivo en el servidor?**
R: Sí. No se confía en la extensión ni en el `Content-Type` del navegador: se
revisa la cabecera `%PDF-`, el final `%%EOF`, el tamaño, que `pdfplumber` pueda
abrir el documento, que tenga al menos una página y que no esté cifrado con
contraseña. Inglés limita a **5 MB**.

**P: ¿El sistema sabe si un PDF es auténtico?**
R: **No.** Valida que sea un PDF legible, no que lo haya emitido la institución.
La autenticidad académica la confirma el personal con la institución emisora.
El sistema no es un verificador de credenciales.

---

### D. Documentos y archivos

**P: ¿Dónde se guardan los archivos?**
R: Fuera de `public/`, `static/` y `media/`. Los comprobantes de Inglés viven en
`storage/secure_uploads/acreditacion_ingles/` y las resoluciones en
`storage/resoluciones/`. No hay URL pública: solo se entregan por vistas que
comprueban rol y propiedad.

**P: ¿Cómo evitan que alguien ponga `../../` en el nombre?**
R: El nombre lo genera el servidor con UUID; el nombre original se guarda solo
como metadato. En las descargas se usa `os.path.basename` y se busca en la
carpeta configurada, nunca en una ruta enviada por el navegador.

**P: ¿Las descargas se pueden cachear?**
R: Las resoluciones responden con `Cache-Control: private, no-store` y
`X-Content-Type-Options: nosniff`. Así el navegador no debe conservarlas ni
interpretarlas como otro tipo.

**P: ¿Hay antivirus o análisis de malware?**
R: **No.** Se valida estructura PDF, no contenido malicioso. Un PDF puede
contener JavaScript o adjuntos internos. Para producción haría falta análisis
antivirus/CDR y, si se visualiza en el navegador, una política de visualización
más estricta.

**P: ¿Qué pasa si el alumno sube un archivo alterado?**
R: El sistema no puede probar que el contenido sea verdadero antes de subirlo.
Sí puede detectar que el archivo cambió **después** de subido, comparando el
SHA-256 registrado. La revisión humana sigue siendo necesaria.

**P: ¿Los comprobantes están cifrados?**
R: **No.** Están en almacenamiento privado, con nombre UUID y hash, pero sin
cifrado en reposo. Solo la resolución de Inglés se cifra. Decirlo con precisión
evita una objeción mayor.

---

### E. Cifrado, integridad y firma

**P: ¿Qué cifran exactamente?**
R: La **resolución PDF de Inglés**. Antes de escribirla se cifra con
**AES-256-GCM**: nonce aleatorio de 12 bytes, el id de la solicitud como dato
autenticado (AAD) y la etiqueta de autenticación incluida. El archivo termina en
`.pdf.enc` y no empieza con `%PDF-`.

**P: ¿Por qué GCM y no CBC?**
R: GCM es cifrado **autenticado**: da confidencialidad y detecta alteraciones en
una sola operación. CBC sin un MAC aparte es más fácil de implementar mal.

**P: ¿De dónde sale la clave?**
R: De `HEPHYS_RESOLUTION_KEY`, **32 bytes aleatorios en hexadecimal**, fuera del
código y de git. Si falta o no mide 32 bytes, el sistema falla en vez de guardar
algo ilegible. En producción debe venir de un gestor de secretos, con copia de
recuperación separada.

**P: ¿Qué pasa si se pierde la clave?**
R: Las resoluciones existentes quedan **ilegibles**. Restaurar la misma clave
junto con la base y los archivos permite recuperarlas. Rotar exige descifrar con
la anterior y volver a cifrar; hoy es un procedimiento documentado, no
automatizado.

**P: ¿El cifrado protege contra un atacante con control del servidor?**
R: **No completamente.** Protege discos, respaldos y accesos indebidos al
almacenamiento, que es el objetivo del cifrado en reposo. Si el atacante lee la
variable de entorno y los archivos, puede descifrar. Para más garantía haría
falta KMS/HSM y separación de funciones. Es una limitación reconocida.

**P: ¿El SHA-256 es una firma digital?**
R: **No.** El hash detecta alteraciones, pero no prueba quién emitió el
documento. Una firma digital requiere PKI, certificados y custodia de llaves de
los firmantes, que el proyecto no tiene. El propio PDF dice: «Este documento no
contiene una firma digital».

**P: Entonces, ¿cifrado, hash o firma?**
R: Son tres cosas distintas: **cifrado** = confidencialidad; **hash** =
integridad; **firma** = autoría y no repudio. Hephys tiene las dos primeras
para Inglés y ninguna firma digital.

**P: ¿Por qué no firmar?**
R: Porque sin PKI institucional una “firma” sería un dibujo o un hash con
nombre bonito. Añadirla sin custodia de llaves daría apariencia de seguridad sin
no repudio real. Primero debe existir la infraestructura institucional.

**P: ¿Por qué la resolución de Traspaso no está cifrada?**
R: El requisito de cifrado se acotó a Inglés. Traspaso usa almacenamiento
privado y hash, pero no AES. **Es una inconsistencia reconocida** y unificar el
cifrado es trabajo futuro. No conviene decir “todas las resoluciones están
cifradas”.

---

### F. Datos, transacciones y bitácora

**P: ¿Cómo garantizan que no queden expedientes a medias?**
R: La creación y los cambios de estado usan `transaction.atomic()`. Si un
detalle viola una restricción, se revierte la solicitud, el expediente, los
detalles y la bitácora. Si se había emitido un archivo, el servicio lo retira.

**P: ¿Cómo evitan duplicados si el alumno hace doble clic?**
R: El servicio bloquea la fila del estudiante con `select_for_update()` y
comprueba si ya hay una solicitud activa dentro de la misma transacción. En
Traspaso, además, hay unicidad de `(traspaso, materia_origen)`.

**P: ¿Qué pasa si dos personas aprueban al mismo tiempo?**
R: El bloqueo de fila serializa la decisión; la segunda encuentra el estado ya
cambiado y recibe **409**, sin emitir otro PDF ni otro movimiento de bitácora.
Diseño sí; **prueba con hilos reales, todavía no**.

**P: ¿La bitácora se puede editar?**
R: La aplicación lo impide: `save()` sobre un renglón existente y `delete()`
lanzan error. La llave foránea usa `PROTECT`, así que no se puede borrar una
solicitud con historial. **No se afirma inmutabilidad a nivel MySQL**: alguien
con permisos de base todavía podría modificarla. Para eso harían falta triggers
o permisos restringidos.

**P: ¿Quién queda registrado en la bitácora?**
R: El usuario autenticado de la petición, tomado por un middleware y guardado
en una `ContextVar`, junto con estado anterior, estado nuevo, comentario y
fecha. En procesos sin petición queda como movimiento automático.

**P: ¿Qué datos personales guardan?**
R: Nombre, matrícula, correo opcional, carrera, semestre y los documentos del
trámite. **No hay aviso de privacidad, política de retención ni evaluación
formal de protección de datos.** Es un pendiente antes de producción.

---

### G. Infraestructura y despliegue

**P: ¿Dónde están los secretos?**
R: En `.env`, que está en `.gitignore`. `SECRET_KEY` es obligatoria: si falta,
Django no arranca. `HEPHYS_RESOLUTION_KEY` no tiene un valor por defecto útil:
si falta o no mide 32 bytes, el cifrado falla al emitir una resolución. El
repositorio solo versiona `.env.example` con nombres de variables, sin valores.

**P: ¿Qué pasa con HTTPS?**
R: Con `DEBUG=False` se activan la redirección a HTTPS, las cookies `Secure` y
el encabezado de proxy de Render. HSTS está desactivado por defecto (`0`) hasta
que el dominio sea definitivo; activarlo antes puede dejar el sitio inaccesible.

**P: ¿Pasaron `check --deploy`?**
R: En local, con `DEBUG=True`, salen **5 avisos** esperables (HSTS, redirección,
cookies seguras y `DEBUG`). Al simular producción con `DEBUG=False`,
`ALLOWED_HOSTS` y HSTS, quedan solo **2 avisos opcionales**: incluir subdominios
y preload de HSTS. No hay avisos críticos con la configuración de producción.

**P: ¿Qué encabezados de seguridad aplican?**
R: `X-Frame-Options: DENY` contra clickjacking, `X-Content-Type-Options:
nosniff`, `Referrer-Policy: same-origin`, cookies de sesión `HttpOnly` y
`SameSite=Lax`. La cookie CSRF no es `HttpOnly` por diseño de Django.

**P: ¿La base de datos usa un usuario con privilegios mínimos?**
R: **Parcialmente.** El script `database/crear_base.sql` crea un usuario
dedicado `hephys_user` con `GRANT ALL PRIVILEGES ON hephys_db.*`: no tiene
privilegios globales, pero sí todos los permisos sobre esa base. Para
privilegios mínimos estrictos convendría separar el usuario que aplica
migraciones del usuario de la aplicación y limitar este último a
SELECT/INSERT/UPDATE/DELETE. En local se puede usar `root`; producción no
debería. MySQL corre en InnoDB, `utf8mb4` y modo estricto, con aislamiento
`READ COMMITTED`.

**P: ¿Hay respaldos?**
R: **No hay respaldo ni restauración probados.** Para producción hay que
respaldar base, carpeta `storage/` y la clave de cifrado; sin la clave, los
archivos cifrados no sirven.

**P: ¿Hay monitoreo o WAF?**
R: Solo `/health` para saber si la instancia y MySQL responden, y logs a
consola. **No hay WAF, SIEM ni alertas de seguridad.** Es una brecha de
operación, no de código.

**P: ¿Por qué no usan S3 o un KMS?**
R: Para el prototipo local, el sistema de archivos privado es suficiente y
sencillo. En producción, almacenamiento de objetos y KMS facilitarían cifrado,
respaldos y rotación de claves. Es una mejora futura, no una afirmación actual.

---

### H. Pruebas y evidencia

**P: ¿Qué pruebas demuestran la seguridad?**
R: La corrida completa del **23 de noviembre de 2026** terminó con **128
pruebas correctas** en MySQL 8.0.46. Incluyen: matriz de roles 4×4, IDOR con
otro alumno y otra secretaría, CSRF, PDF inválido, hash alterado, cifrado en
disco, rollback con limpieza de archivo, transiciones inválidas y bitácora
append-only. El log está en `outputs/suite-mysql-2026-11-23.log`.

**P: ¿Hicieron pentest?**
R: **No.** Hay pruebas funcionales y de regresión, pero no un informe de
pentest, SAST ni DAST. Está identificado como trabajo pendiente (HEP-18 y
HEP-19). Decir “probamos los flujos críticos” es correcto; decir “auditamos la
seguridad” no lo es.

**P: ¿Cómo evitan regresiones de seguridad?**
R: Cada corrección de seguridad debe venir con una prueba; la suite completa se
ejecuta antes de cerrar un cambio, `manage.py check` valida la configuración y
`makemigrations --check` detecta modelos sin migración.

**P: ¿Qué es lo más fuerte y lo más débil?**
R: Lo más fuerte es la **autorización en servidor con filtros de ámbito** y la
**transaccionalidad**; lo más débil es la **falta de pentest, MFA y gestión
externa de claves**. Reconocerlo da más credibilidad que ocultarlo.

---

## 4. Respuestas de una línea

| Pregunta | Respuesta corta |
|---|---|
| ¿Todo está cifrado? | Solo la resolución de Inglés; el resto es almacenamiento privado. |
| ¿El hash es firma? | No: integridad sí, autoría no. |
| ¿Hay MFA? | No. |
| ¿Hay pentest? | No; hay 128 pruebas funcionales. |
| ¿Dónde está la clave? | En `.env`, 32 bytes; en producción, en un gestor de secretos. |
| ¿Qué pasa si cambio el id? | 404. |
| ¿Y si apruebo dos veces? | 409, sin segundo PDF. |
| ¿Quién dictamina Inglés? | Secretaría Académica; no la secretaría de grupo. |
| ¿La bitácora es inmutable? | A nivel de aplicación; no a nivel MySQL. |
| ¿Ya está en producción? | No; está preparado para despliegue y probado en local. |

---

## 5. No digas / di

| No digas | Di |
|---|---|
| «Todo está cifrado» | «La resolución de Inglés usa AES-256-GCM; el resto, almacenamiento privado» |
| «El hash es una firma» | «El hash verifica integridad; no hay firma digital ni PKI» |
| «Es completamente seguro» | «Tiene controles implementados y probados; faltan pentest y operación segura» |
| «Nadie puede entrar» | «El servidor rechaza roles y objetos ajenos; no hay MFA» |
| «Ya está en producción» | «Está preparado para desplegarse; lo validado es local» |
| «Cumplimos privacidad» | «Hay acceso restringido; falta aviso de privacidad y retención» |
| «Probamos concurrencia» | «Usamos bloqueo de fila; falta la prueba con hilos reales» |

---

## 6. Demo de seguridad en 5 minutos

1. **Sin sesión**: abrir una URL privada → redirección al login.
2. **Alumno A**: ver su solicitud; copiar la URL y abrirla como **Alumno B** →
   404.
3. **Secretaría de grupo**: intentar aprobar Inglés por URL directa → 403.
4. **Coordinación**: abrir un expediente de alta → 404; abrir su Traspaso → 200.
5. **Secretaría Académica**: aprobar Inglés; mostrar el archivo `.pdf.enc` en
   disco (no empieza con `%PDF-`) y la descarga que sí entrega el PDF.
6. **Bitácora**: mostrar el renglón con usuario, fecha y estados; intentar
   editar el renglón desde el admin → error.
7. **Terminal**: `python manage.py check --deploy` y explicar los avisos.

---

## 7. Mapa de evidencia

| Tema | Archivo |
|---|---|
| Roles y 403 | `app/controllers/decoradores.py`, `tests/test_matriz_roles.py` |
| IDOR y descargas | `app/views/estudiante.py`, `tests/test_roles.py`, `tests/test_traspaso.py` |
| Login y bloqueo | `app/views/autenticacion.py`, `app/controllers/limite_intentos.py`, `tests/test_usuario.py` |
| CSRF y XSS | `config/settings.py`, `templates/`, `tests/test_plantillas.py` |
| Cifrado y hash | `app/controllers/resoluciones.py`, `docs/HEP-10.md`, `tests/test_ingles_panel.py` |
| Transacciones | `app/controllers/servicios_traspaso.py`, `tests/test_traspaso.py` |
| Bitácora | `app/models/solicitud.py`, `app/controllers/auditoria.py`, `tests/test_seguridad.py` |
| Base de datos | `config/database.py`, `database/README.md`, `database/crear_base.sql` |
| Configuración | `config/settings.py`, `.env.example`, `README.md` |
| Evidencia de pruebas | `outputs/suite-mysql-2026-11-23.log` |
