# Base de datos MySQL de Hephys

Este directorio contiene todo lo necesario para crear y revisar la base de
datos `hephys_db`. La fuente de verdad del esquema son los modelos de Django:
`python manage.py migrate` crea las tablas a partir de ellos. Los archivos
`.sql` son para crear la base y para documentar la estructura en la tesis.

| Archivo | Para qué sirve |
|---|---|
| `crear_base.sql` | Crea `hephys_db` y el usuario `hephys_user` con permisos solo sobre esa base. |
| `hephys_db.sql` | Volcado de referencia de 19 tablas, anterior a la migración 0005. Incluye `DROP TABLE`. Para crear el esquema vigente de 21 tablas se usan las migraciones de Django. |

## Puesta en marcha

```bash
# 1. Crear la base (una sola vez)
mysql -u root -p < database/crear_base.sql

# 2. Configurar .env (copia de .env.example)
#    DB_NAME=hephys_db
#    DB_USER=hephys_user
#    DB_PASSWORD=...

# 3. Crear las tablas desde los modelos
python manage.py migrate
python manage.py createcachetable

# 4. Comprobar conexión, motor, tablas y columnas de ambos módulos
python manage.py verificar_bd
```

`verificar_bd` compara las tablas y columnas requeridas con los modelos
de Django. Si falta una tabla o una columna, indica cuál y termina con error.
Para revisar el estado de una copia MySQL antes de la integración
institucional, usa `python manage.py migrate --plan` y conserva su salida junto
con el resultado de `verificar_bd`.

## Modelo relacional (documentado en las semanas 9, 10 y 12)

| Tabla | Modelo Django | Contenido |
|---|---|---|
| `usuarios` | `app.models.usuario.User` | Cuentas, rol (`alumno`, `secretaria_grupo`, `coordinador`, `administrador`) y estado (`is_active`). |
| `estudiantes` | `app.models.estudiante.Estudiante` | Datos académicos del alumno y secretaria asignada. |
| `secretarias` | `app.models.secretaria.Secretaria` | Perfil de la secretaria de grupo. |
| `tramites` | `app.models.solicitud.Solicitud` | Solicitud general: folio único, tipo, estado, fechas, revisor y resolución. |
| `bitacora_transaccional` | `app.models.solicitud.BitacoraTransaccional` | Trazabilidad de cada alta y cambio de estatus. |
| `comprobantes_pago` | `app.models.solicitud.ComprobantePago` | Papeletas de pago con folio. |
| `comprobantes_ingles` | `app.models.solicitud.ComprobanteIngles` | Comprobantes PDF de Acreditación de Inglés: nombre original, nombre UUID, hash SHA-256 y tamaño. |
| `traspasos` | `app.models.traspaso.Traspaso` | Expediente relacionado con una solicitud, institución y programa de origen, y dictamen. |
| `detalles_traspaso` | `app.models.traspaso.DetalleTraspaso` | Materias de origen, calificaciones, créditos y equivalencias revisadas por coordinación. |

### Tablas de apoyo

| Tabla | Modelo Django | Contenido |
|---|---|---|
| `app_periodotramite` | `app.models.solicitud.PeriodoTramite` | Ventanas de apertura y cierre por tipo de trámite. |
| `app_calendariomatricula` | `app.models.solicitud.CalendarioMatricula` | Fechas de matrícula por prefijo de matrícula. |
| `app_experienciaeducativa` | `app.models.solicitud.ExperienciaEducativa` | Catálogo de experiencias educativas y créditos. |
| `app_experienciaeducativaoferta` | `app.models.solicitud.ExperienciaEducativaOferta` | Oferta por NRC, docente, horario y cupo. |
| `app_carrera` | `app.models.administrador.Carrera` | Catálogo de carreras de la FEI. |
| `app_horarioexamen` | `app.models.administrador.HorarioExamen` | Horarios de examen por carrera y periodo. |

### Tablas eliminadas por estar en desuso

`catalogo_tramites`, `requisitos_tramite`, `detalle_traspasos`,
`certificados_ingles`, `observaciones_solicitud`, `documentos_solicitud`,
`auth_group`, `auth_group_permissions`, `usuarios_groups` y
`usuarios_user_permissions`. La migración `app.0003_limpieza_tablas` las
elimina y el comando `verificar_bd` avisa si alguna reaparece.

### Estado de los módulos nuevos

El tablero incluye **Acreditación de Inglés** (HEP-09 y HEP-10) y
**Equivalencia/Revalidación de EE** (HEP-11, HEP-12 y HEP-15).

- **HEP-09 ya está implementado**: la tabla `comprobantes_ingles` y la
  migración `app.0004_alter_solicitud_tipo_tramite_comprobanteingles` guardan el
  PDF con nombre UUID y hash SHA-256.
- **HEP-10** usa los campos de dictamen y resolución de `tramites` agregados
  en la migración 0005. El PDF privado tiene una huella SHA-256 para
  comprobar su integridad. La resolución de Inglés se cifra con AES-256-GCM antes de almacenarse; la de Traspaso se guarda como PDF normal en la misma carpeta privada.
- **Traspaso** usa `traspasos` y `detalles_traspaso`, creadas por la
  migración 0005. `detalle_traspasos` era la tabla anterior eliminada por 0003.

El 14 de noviembre de 2026 `verificar_bd` confirmó **21 tablas InnoDB**
en MySQL 8.0.46 y la estructura completa del modelo relacional.

## Decisiones de seguridad reflejadas en el esquema

Hephys autoriza por `usuarios.rol` y no utiliza grupos de Django. Por ello
`Group` se retira del registro del administrador en `app/admin/__init__.py`;
no debe mostrarse un enlace a `/admin/auth/group/` ni recrearse `auth_group`
para resolver ese enlace. La administración de cuentas utiliza el modelo
`User` y su campo `rol`.

- **InnoDB + transacciones**: las altas y los cambios de estado usan
  `transaction.atomic()`; la bitácora se escribe en la misma transacción.
- **Consultas parametrizadas**: HEP-09 usa el ORM de Django y mysqlclient para
  enlazar valores de consultas, sin concatenar datos del alumno en SQL.
  `EMULATE_PREPARES` es una opción de PDO y no se utiliza aquí; la
  parametrización no implica preparación nativa de cada consulta en MySQL.
- **Folio único**: `tramites.folio` es `UNIQUE` y se genera en el servidor con
  `secrets`, nunca se recibe del formulario.
- **Bitácora append-only**: la aplicación no edita ni borra
  `bitacora_transaccional`; el FK usa `PROTECT` para conservar la evidencia.
- **Archivos**: los comprobantes médicos, las papeletas y los comprobantes de
  Inglés se guardan fuera de `static/` y solo se descargan mediante una vista
  con control de rol y propiedad. El comprobante de Inglés usa nombre UUID y se
  valida contra su hash SHA-256 antes de entregarse.
- **Modo estricto**: `STRICT_TRANS_TABLES` rechaza datos truncados o
  inválidos en lugar de guardarlos a medias.

