# Hephys — Sistema Web para la Gestión de Trámites Escolares en la FEI

Sistema web para automatizar los trámites académicos de la Facultad de
Estadística e Informática (FEI) de la Universidad Veracruzana.

> **Estado de esta versión.** Están terminados el inicio de sesión, el registro
> de alumnos, los paneles de la Secretaría Académica y de la secretaria de
> grupo, y la pantalla **Trámites Escolares**. De esa pantalla funcionan dos
> flujos completos: **Acreditación de Inglés** (HEP-09 y HEP-10) y
> **Equivalencia/Revalidación de EE** (HEP-11, HEP-12 y HEP-15). Secretaría
> Académica consulta el informe de resultados de los dos módulos (HEP-14).
> Las otras cuatro fichas del catálogo describen trámites heredados.
>
> **Inglés** ya tiene formulario, carga PDF protegida, panel de dictamen de la
> Secretaría Académica, resolución PDF cifrada con AES-256-GCM, hash SHA-256 y
> pruebas. **Equivalencia/Revalidación** tiene modelos, formulario del alumno,
> panel de coordinación, dictamen final de la Secretaría Académica, resolución
> protegida y bitácora.
> La correspondencia completa entre el tablero y el repositorio está en
> [`TABLERO.md`](TABLERO.md). Antes de empezar, lee
> [`GUIA_DESARROLLO.md`](GUIA_DESARROLLO.md).

## Nombre y significado

**Hephys** es un juego entre **Hephaestus** (Hefesto, dios griego de la forja y
la tecnología) y *system*. El logotipo combina un pergamino —los trámites— con
una pluma griega —la autorización—, y el eslogan del proyecto es
**"Todos tus trámites, en un solo sistema"**.

## Roles

| Rol | Qué puede hacer en esta versión |
|---|---|
| **Alumno** | Registrarse, iniciar sesión, ver la lista de trámites, consultar "Mis solicitudes" e historial y descargar sus comprobantes. |
| **Secretaría Académica** (`administrador`) | Configurar periodos de altas y bajas, subir la oferta y el calendario de exámenes, gestionar cupos y cuentas, resolver los dos trámites y consultar resultados de estudiantes. |
| **Secretaria de grupo** | Aprobar o rechazar las solicitudes de sus alumnos, excepto Inglés, cuyo dictamen corresponde a la Secretaría Académica, y consultar su historial. |
| **Coordinación académica** (`coordinador`) | Revisar expedientes de Equivalencia/Revalidación y turnar las solicitudes procedentes a Secretaría Académica (HEP-12). |

La autorización se resuelve con el campo `rol` de `usuarios`, no con grupos ni
permisos individuales de Django.

## Alcance y plan de trabajo

El cronograma de `Entrega Final/Cronograma.xlsx` organiza el trabajo en cinco
fases. Los identificadores de esta tabla corresponden a las tarjetas de Trello.

| Bloque | Tarjetas | Estado en el repositorio |
|---|---|---|
| Base recibida y adaptaciones | HEP-01, HEP-03, HEP-05, HEP-06, HEP-08 | Autenticación, cuatro roles, ORM/MySQL, bitácora y transacciones. La verificación de los ocho puntos de HEP-08 está en [`docs/HEP-08.md`](docs/HEP-08.md); las demás tarjetas conservan sus brechas documentales en `TABLERO.md`. |
| Catálogo de trámites | HEP-02 | Inglés y Equivalencia/Revalidación se solicitan desde el catálogo. Las otras cuatro fichas presentan la descripción del trámite. |
| Acreditación de Inglés | HEP-09, HEP-10 | HEP-09 figura en Terminados. Secretaría Académica resuelve Inglés. El PDF se cifra en reposo con AES-256-GCM y se verifica con SHA-256 en la descarga autorizada. Configuración en [HEP-10](docs/HEP-10.md). |
| Equivalencia/Revalidación de EE | HEP-11, HEP-12, HEP-15 | Modelos `traspasos` y `detalles_traspaso`, servicios transaccionales, revisión por Coordinación, resolución de Secretaría Académica y bitácora. |
| Resultados de estudiantes | HEP-14 | Informe por periodo y corte, disponible en Secretaría Académica. [Alcance y muestra](docs/HEP-14.md). |
| Integración institucional | HEP-16 a HEP-18 | Inventario de los módulos y verificación de esquema y pruebas en la base local. La integración y la validación corresponden a la nueva versión institucional. |
| Evaluación y operación | HEP-19 a HEP-21 | Pendientes las sesiones de usabilidad, la medición de tiempos y la documentación de la versión integrada. |
| Tesis | HEP-04, HEP-07, HEP-13 y HEP-22 a HEP-24 | Elaboración y revisión académica. [Borrador técnico de la propuesta](docs/HEP-13.md). |

La matriz tarjeta por tarjeta, con evidencia y brechas, está en
[`TABLERO.md`](TABLERO.md).

## Tecnologías

| Componente | Versión / uso |
|---|---|
| Python | 3.12 o superior |
| Django | 6.0.5 |
| Base de datos | MySQL 8 (`utf8mb4`, InnoDB, modo estricto) |
| Driver | `mysqlclient` 2.2.8 |
| PDF | `pdfplumber` (horarios, oferta educativa y calendarios de exámenes) |
| Imágenes | `Pillow` |
| Estáticos | WhiteNoise |
| Producción | Gunicorn |
| Configuración | `python-decouple` (`.env`) |
| Frontend | Plantillas Django, Bootstrap 5.3.8, Font Awesome Free 6.7.2, CSS y JavaScript |

El proyecto usa **solo MySQL**; no hay soporte para SQLite.

HEP-09 permite solicitar Inglés desde **Trámites Escolares → Acreditación de
Inglés** con un comprobante PDF obligatorio de hasta 5 MB y observaciones
opcionales. Valida estructura y páginas, guarda el archivo privado y permite
consultar el trámite en **Mis solicitudes**. La evidencia de implementación y
los límites de la validación están en [`docs/HEP-09.md`](docs/HEP-09.md).

## Estructura del proyecto

```text
Hephys/
├── app/                          # App Django única con las capas documentadas
│   ├── admin/                    # Registro de modelos en el panel de Django
│   ├── controllers/              # Lógica de negocio y transacciones
│   │   ├── servicios_solicitud.py          # Altas, bajas, constancias, pagos
│   │   ├── servicios_administracion.py     # Periodos, oferta y exámenes
│   │   ├── reglas.py                       # Reglas académicas
│   │   ├── auditoria.py                    # Bitácora transaccional
│   │   ├── validadores.py                  # Validación de archivos PDF
│   │   ├── lectores_pdf.py                 # Horarios y papeletas
│   │   ├── lectores_pdf_administracion.py  # Oferta y calendarios
│   │   ├── normalizacion.py                # Texto de carreras y materias
│   │   ├── utils_solicitud.py              # Utilidades de trámites
│   │   ├── decoradores.py                  # Control de roles
│   │   ├── limite_intentos.py              # Protección contra fuerza bruta
│   │   ├── middleware.py / signals.py      # Auditoría automática
│   │   └── constantes_*.py / excepciones_*.py
│   ├── migrations/               # 0001_initial a 0005_traspaso_dictamen_resolucion
│   ├── management/commands/      # verificar_bd
│   ├── models/                   # Persistencia (ORM sobre MySQL)
│   │   ├── usuario.py            # User, roles y estado de la cuenta
│   │   ├── estudiante.py         # Estudiante
│   │   ├── secretaria.py         # Secretaria de grupo
│   │   ├── solicitud.py          # Solicitud, bitácora, comprobantes y periodos
│   │   ├── traspaso.py           # Traspaso, detalles de equivalencia y estados
│   │   └── administrador.py      # Carrera y horarios de examen
│   ├── templatetags/             # Filtros de plantillas
│   └── views/                    # Vistas y formularios por rol
│       ├── autenticacion.py      # Login, logout y registro
│       ├── estudiante.py         # Mis solicitudes, historial y documentos
│       ├── secretaria.py         # Panel y revisión de solicitudes
│       ├── coordinacion.py       # Panel de dictamen de Traspaso
│       ├── administracion.py     # Panel de la Secretaría Académica
│       ├── tramites.py           # Lista de trámites del alumno
│       ├── salud.py              # Sonda /health
│       └── forms/                # Formularios y validación
├── config/                       # Configuración y enrutamiento
│   ├── database.py               # Conexión MySQL centralizada
│   ├── settings.py
│   ├── urls/                     # Rutas por módulo
│   ├── asgi.py
│   └── wsgi.py
├── database/                     # crear_base.sql, hephys_db.sql y README
├── public/                       # Raíz pública
│   ├── static/                   # CSS, JS e imágenes compartidas y por módulo
│   └── README.md
├── storage/                      # Documentos fuera de la zona pública
│   ├── secure_uploads/           # Documentos sensibles; incluye acreditacion_ingles/
│   └── resoluciones/             # Resoluciones y constancias emitidas
├── templates/                    # Plantillas compartidas y por módulo
├── tests/                        # Pruebas automatizadas
├── postman/                      # Colección de pruebas manuales de los endpoints
├── Papeles/                      # Archivos subidos (se crea al ejecutar; no se versiona)
├── .env.example                  # Plantilla de variables de entorno
├── ESTRUCTURA.md                 # Mapeo detallado de la estructura
├── GUIA_DESARROLLO.md            # Cómo continuar el proyecto
├── TABLERO.md                    # Trazabilidad entre el tablero y el repositorio
├── manage.py
└── requirements.txt
```

## Base de datos

La fuente de verdad del esquema son los modelos de Django. El esquema actual
tiene **21 tablas**:

| Grupo | Tablas |
|---|---|
| Modelo relacional | `usuarios`, `estudiantes`, `secretarias`, `tramites`, `bitacora_transaccional`, `comprobantes_pago`, `comprobantes_ingles`, `traspasos`, `detalles_traspaso` |
| Apoyo | `app_periodotramite`, `app_calendariomatricula`, `app_experienciaeducativa`, `app_experienciaeducativaoferta`, `app_carrera`, `app_horarioexamen` |
| Infraestructura Django | `auth_permission`, `django_admin_log`, `django_content_type`, `django_migrations`, `django_session`, `cache_sistema` |

> `comprobantes_ingles` guarda el nombre UUID, el hash SHA-256 y el
> tamaño del PDF; el archivo vive en `storage/secure_uploads/acreditacion_ingles`.
> La migración `app.0005_traspaso_dictamen_resolucion` agrega los campos de
> dictamen y resolución a las solicitudes y crea las tablas actuales de
> Traspaso. El panel de validación de Inglés reutiliza esos campos.
> Consulta [HEP-10](docs/HEP-10.md) para el flujo y los controles de descarga.

Características de la conexión:

- MySQL 8 con `utf8mb4` / `utf8mb4_unicode_ci`.
- Todas las tablas usan **InnoDB** (transacciones ACID).
- `sql_mode` estricto: rechaza datos truncados o inválidos.
- Aislamiento `READ COMMITTED` y reutilización de conexiones (`CONN_MAX_AGE`).
- Credenciales solo en `.env`.

El detalle de cada tabla, las decisiones de seguridad y las tablas eliminadas
están en [`database/README.md`](database/README.md).

## Rutas principales

| Ruta | Quién entra | Función |
|---|---|---|
| `/` | Público | Redirige al login |
| `/login/`, `/logout/` | Público | Inicio y cierre de sesión |
| `/registro/` | Público | Registro de alumnos |
| `/solicitudes/lista-tramites/` | Alumno | Tarjetas de trámites |
| `/solicitudes/ingles/` | Alumno | Formulario de Acreditación de Inglés (PDF) |
| `/estudiante/mis-solicitudes/` | Alumno | Solicitudes en trámite |
| `/estudiante/historial/` | Alumno | Historial de solicitudes |
| `/estudiante/ver-comprobante/` | Alumno, secretaria, administrador | Descarga de papeleta |
| `/estudiante/ver-horario/<id>/` | Alumno, secretaria, administrador | Descarga del horario PDF |
| `/estudiante/ver-documento-medico/<id>/` | Alumno, secretaria, administrador | Descarga de justificante |
| `/estudiante/ver-comprobante-ingles/<id>/` | Alumno, secretaria, administrador | Descarga protegida del comprobante de Inglés (valida hash) |
| `/secretaria/` | Secretaria de grupo | Panel de revisión |
| `/administrador/` | Secretaría Académica | Panel de configuración |
| `/administrador/usuarios/` | Secretaría Académica | Alta y edición de usuarios |
| `/admin/` | Superusuario | Admin de Django |
| `/health` y `/health/` | Público | Sonda de salud (JSON) |

## Instalación local

### 1. Requisitos previos

- Python 3.12 o superior.
- MySQL 8 en ejecución (servicio `MySQL80` en Windows).
- MySQL Connector/C, necesario para compilar `mysqlclient` en Windows.

### 2. Obtener el proyecto

Si lo recibiste como **zip**, descomprímelo y abre una terminal en la carpeta
que contiene `manage.py`:

```bat
cd ruta\donde\lo\descomprimiste\Hephys
```

Si está en GitHub:

```bash
git clone <URL-de-este-repositorio>
cd Hephys
```

### 3. Crear y activar el entorno virtual

```bash
python -m venv venv
```

Windows (CMD):

```bat
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

Sabes que está activo cuando la línea de la terminal empieza con `(venv)`.

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

Si falla `mysqlclient`, instala MySQL Connector/C (incluye las librerías de
desarrollo) y vuelve a ejecutar el comando. El proyecto solo soporta MySQL,
así que `mysqlclient` es obligatorio.

### 5. Crear la base de datos

```bash
mysql -u root -p < database/crear_base.sql
```

El script crea `hephys_db` con `utf8mb4`, un usuario `hephys_user` con permisos
solo sobre esa base y muestra el charset resultante. También puedes crearla
desde MySQL Workbench:

```sql
CREATE DATABASE hephys_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Configurar el `.env`

Copia `.env.example` como `.env` (en Windows: `copy .env.example .env`) y
ajusta los valores:

```env
SECRET_KEY=una-clave-larga-y-aleatoria
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=

DB_NAME=hephys_db
DB_USER=root
DB_PASSWORD=tu-password
DB_HOST=localhost
DB_PORT=3306
DB_CONN_MAX_AGE=60
DB_SSL=False
```

Genera la `SECRET_KEY` con:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

> El archivo `.env` **nunca** se sube a git.

### 7. Crear las tablas y verificar la conexión

```bash
python manage.py migrate
python manage.py createcachetable
python manage.py verificar_bd
```

`verificar_bd` muestra motor, versión de MySQL, charset, `sql_mode`, número de
tablas y confirma que todas usan InnoDB y que no quedan tablas en desuso.

Después de actualizar el código, ejecuta también `python manage.py migrate`
en la base que utiliza la página. `python manage.py migrate --check` confirma
que no queden migraciones pendientes. Las pruebas usan su propia base: que
pasen no garantiza que la base habitual tenga las columnas nuevas. Un error
como `Unknown column 'dictamen'` indica que hay que revisar esa sincronización.

### 8. Crear el primer usuario

```bash
python manage.py createsuperuser
```

Entra a `http://127.0.0.1:8000/admin/`, abre ese usuario y cambia su **Rol** a
*Secretaría Académica*. Con esa cuenta puedes dar de alta secretarias de grupo
desde `/administrador/usuarios/crear/`. Los alumnos se registran solos en
`/registro/` y deben elegir una secretaria activa, así que **primero debe
existir al menos una secretaria de grupo**.

### 9. Ejecutar

```bash
python manage.py runserver
```

Abre `http://127.0.0.1:8000/`.

### Recuperación de contraseña

La opción **Olvidé mi contraseña** solicita la matrícula o el usuario y el
correo registrado. Django envía un enlace de un solo uso que vence en
30 minutos. Las cuentas sin correo pueden actualizarlo mediante Secretaría
Académica en **Control de usuarios**.

Para enviar correos reales, configura en el entorno `EMAIL_HOST`,
`EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` y
`DEFAULT_FROM_EMAIL`. Usa `EMAIL_USE_TLS` o `EMAIL_USE_SSL` según
tu proveedor. En producción, configura `PASSWORD_RESET_ORIGIN` con la
dirección pública HTTPS de Hephys. Las pruebas capturan el correo en memoria.

## Pruebas

```bash
python manage.py test
```

El comando descubre los archivos `test_*.py` de `tests/`:

| Archivo | Cubre |
|---|---|
| `test_estructura.py` | Carpetas documentadas, estáticos, esquema y tablas eliminadas |
| `test_seguridad.py` | Folio generado en servidor y bitácora append-only |
| `test_usuario.py` | Login y bloqueo por intentos (por IP y por usuario) |
| `test_solicitud.py` | Pantallas del alumno, historial y modelo relacional |
| `test_administrador.py` | Validaciones del panel: periodos, calendario, oferta, exámenes y cupos |
| `test_plantillas.py` | HTML de las plantillas (etiquetas y atributos bien formados) |
| `test_salud.py` | Sonda `/health` (200 y 503) |
| `test_documentacion.py` | Cobertura de las 24 tarjetas vigentes en `TABLERO.md` y enlace desde el README |
| `test_roles.py` | 403 por rol, redirección sin sesión, logout, propiedad de solicitudes (IDOR), alcance de secretaría y rollback de aprobación |
| `test_matriz_roles.py` | Login de los cuatro roles, matriz de paneles y acciones, cuentas deshabilitadas, cierre de sesión y prevención de elevación de rol |
| `test_admin.py` | Administrador de Django sin grupos eliminados; listado y edición de usuarios |
| `test_ingles.py` | HEP-09: PDF válido, rechazo de archivo inválido o mayor a 5 MB, duplicados, descarga del dueño, IDOR, hash alterado y rollback con limpieza de archivo |
| `test_ingles_panel.py` | HEP-10: dictamen de la Secretaría Académica, resolución cifrada en disco, descarga descifrada, aprobación repetida y bitácora |
| `test_traspaso.py` | HEP-11, HEP-12 y HEP-15: creación transaccional, restricciones, paneles, cambios de estado y acceso a expedientes |

El 23 de noviembre de 2026 pasaron **128 pruebas** en una base de pruebas de
MySQL 8.0.46, sin fallos. La corrida cubre los flujos de Inglés y Traspaso,
incluido el rechazo de una aprobación repetida sin perder la resolución.
Registro completo en
[`outputs/suite-mysql-2026-11-23.log`](outputs/suite-mysql-2026-11-23.log).
[Evidencia de HEP-10](docs/HEP-10.md)

### Pruebas manuales con Postman

La carpeta [`postman/`](postman/README.md) contiene
`Hephys.postman_collection.json`, una colección v2.1 con **33 peticiones en 6
carpetas** que recorre los endpoints reales:

| Carpeta | Qué prueba |
|---|---|
| `00 · Sin sesión` | Redirección al login en una vista privada |
| `01 · Salud` | `/health` y `/health/` |
| `02 · Sesión alumno` | Login, trámites, mis solicitudes, historial y 403 por rol |
| `03 · Sesión secretaría` | Panel de revisión e historial |
| `04 · Sesión administración` | Panel, usuarios, pendientes y pantallas de configuración |
| `05 · Admin de Django` | Login del admin, índice y logout |

La colección obtiene el token CSRF, inicia sesión y conserva las cookies; cada
carpeta cierra la sesión anterior y vuelve a autenticarse porque el login cambia
el usuario. Ajusta las variables (`baseUrl`, matrículas y contraseñas) antes de
ejecutarla. Los detalles están en [`postman/README.md`](postman/README.md).

## Despliegue en Render

**Build Command**

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py createcachetable
```

**Start Command**

```bash
gunicorn config.wsgi:application
```

**Variables de entorno**

| Variable | Valor |
|---|---|
| `SECRET_KEY` | clave larga y aleatoria |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `tu-app.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://tu-app.onrender.com` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | datos del servidor MySQL |
| `DB_SSL` | `True` si el proveedor exige conexión cifrada (por ejemplo Aiven) |
| `DB_SSL_CA` | ruta al certificado CA, solo si el proveedor la pide |
| `DB_CONN_MAX_AGE` | segundos de reutilización de la conexión (`60` por defecto) |
| `SECURE_SSL_REDIRECT` | `True` por defecto con `DEBUG=False` |
| `SECURE_HSTS_SECONDS` | `0` hasta que el dominio sea definitivo |

**Health check**

Configura la ruta `/health` en Render. Responde `200` con
`{"status": "ok", "database": "ok"}` cuando Django y MySQL están operativos, y
`503` si la base de datos no responde, para que el balanceador no envíe tráfico
a una instancia rota.

## Seguridad (resumen)

- **Autorización por rol**: cada vista lleva `@rol_requerido`; no se usan
  grupos ni permisos individuales de Django. El middleware de auditoría solo
  identifica al usuario responsable, no autoriza: son dos controles distintos.
- **Propiedad de los datos**: las consultas filtran por el usuario conectado,
  de modo que un alumno no puede ver solicitudes de otro cambiando el id.
- **Contraseñas** con los cuatro validadores de Django y el hasher por defecto
  de Django (PBKDF2); no se usa bcrypt.
- **Fuerza bruta**: 5 intentos fallidos por usuario + IP y 20 por usuario desde
  cualquier IP; bloqueo de 15 minutos en la caché compartida.
- **CSRF** activo. Con `DEBUG=False` se configuran las cookies de sesión y
  CSRF como `Secure`; la cookie de sesión es `HttpOnly` y ambas usan
  `SameSite=Lax`. La cookie CSRF no es `HttpOnly` por defecto. La redirección
  HTTPS se activa por defecto en producción y depende de su configuración;
  los certificados y el proxy deben verificarse en el despliegue.
- **SQL**: las consultas de HEP-09 usan parámetros a través del ORM de Django
  y mysqlclient. Esto no implica preparación nativa de todas las consultas
  en el servidor; `EMULATE_PREPARES` pertenece a PDO, no a esta configuración.
- **Bitácora**: la aplicación no edita ni borra `bitacora_transaccional`; las
  pruebas verifican que el admin no la modifica y que la llave foránea
  `PROTECT` impide borrar una solicitud con historial. No se afirma
  inalterabilidad absoluta a nivel de base de datos.
- **Archivos**: justificantes, papeletas, comprobantes de Inglés y resoluciones
  se guardan fuera de `public/`, `static/` y `media/`, y solo se descargan
  mediante vistas con control de rol y propiedad. El comprobante de Inglés usa
  nombre UUID y se verifica contra su hash SHA-256 antes de entregarse.
- **Cifrado en reposo**: la resolución PDF de Inglés se cifra con AES-256-GCM
  (nonce de 12 bytes, id de la solicitud como dato asociado) y se guarda como
  `.pdf.enc`; al descargarla se descifra y se verifica el SHA-256 del PDF en
  claro. La clave de 32 bytes vive en `HEPHYS_RESOLUTION_KEY`. El cifrado cubre
  solo la resolución de Inglés; la de Traspaso y los comprobantes subidos usan
  almacenamiento privado sin cifrado. El hash no es una firma digital: no hay
  PKI ni no repudio.
- **Secretos**: credenciales únicamente en `.env`; nunca en el código ni en git.

La [verificación de seguridad de HEP-09](docs/HEP-09.md#seguridad-documentada-y-evidencia)
separa controles implementados, pruebas ejecutadas y comprobaciones pendientes
del despliegue. En la configuración local revisada `DEBUG=True`; el resultado
satisfactorio de las pruebas funcionales no equivale a estar listo para producción.

## Documentación relacionada

- [`TABLERO.md`](TABLERO.md) — trazabilidad entre el tablero de Trello y el repositorio.
- [`docs/DISENO.md`](docs/DISENO.md) — diseño institucional, plantillas compartidas y navegación adaptable.
- [`docs/ROLES.md`](docs/ROLES.md) — verificación de permisos por rol y requisitos de las cuentas.
- [`docs/PREGUNTAS-PRESENTACION.md`](docs/PREGUNTAS-PRESENTACION.md) — guía de preguntas para la presentación.
- [`docs/PREGUNTAS-SEGURIDAD.md`](docs/PREGUNTAS-SEGURIDAD.md) — modelo de amenazas, controles, límites y demo de seguridad.
- [`ESTRUCTURA.md`](ESTRUCTURA.md) — mapeo de carpetas y capas.
- [`GUIA_DESARROLLO.md`](GUIA_DESARROLLO.md) — cómo continuar y agregar trámites.
- [`database/README.md`](database/README.md) — esquema, tablas y seguridad.
- [`postman/README.md`](postman/README.md) — cómo ejecutar la colección de Postman.
- [`storage/README.md`](storage/README.md) — manejo de documentos sensibles.
- [`public/README.md`](public/README.md) — recursos estáticos.

## Autoras

Proyecto desarrollado como parte de la tesis universitaria por:

- Karen Esperanza López Yoval
- Norma Isabel Torales Quintana
