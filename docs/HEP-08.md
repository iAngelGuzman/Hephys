# HEP-08: verificación de arquitectura, persistencia y roles

Revisión del 10 de noviembre de 2026. [Tarjeta de Trello](https://trello.com/c/b6VJ7URZ).

## Alcance

Se contrastan los ocho puntos de la lista «Pruebas de acceso por rol y
persistencia (Django)» con el código y con una ejecución en la base aislada
`test_hephys_db` de MySQL. Las pruebas crean cuentas y expedientes ficticios;
no modifican las solicitudes de la base habitual.

**Resultado:** 36 pruebas correctas en 305,257 segundos, sin fallos ni
incidencias en la comprobación de Django. Los resultados obtenidos coinciden
con los esperados en los ocho puntos de la matriz inferior.

El 10 de noviembre Trello mostraba seis de ocho puntos marcados. El 14 de
noviembre HEP-08 figura en **Terminados**, con **8/8** puntos marcados.

La estructura actual utiliza modelos en `app/models`,
servicios y controles en `app/controllers`, vistas en `app/views`, rutas en
`config/urls` y plantillas en `templates`. La reorganización de la base
recibida se describe en `ESTRUCTURA.md`; Django, la autenticación, el ORM y
las transacciones heredadas se reutilizan.

## Matriz de comprobación

| Punto de Trello | Rol o contexto | Acción | Resultado esperado | Pruebas y evidencia |
|---|---|---|---|---|
| 1. Alumno | Alumno autenticado | Abrir su catálogo y después intentar entrar al panel administrativo. | Panel propio 200; administración 403. | `tests.test_matriz_roles.MatrizRolesTests.test_paneles_permitidos_y_prohibidos_para_cada_rol` y `tests.test_roles.AccesoPorRolTests`. |
| 2. Persistencia | Secretaría de grupo; servicios de Traspaso | Aprobar un alta con un NRC sin cupo; crear un expediente con detalles repetidos. | Error controlado, cupo inicial intacto y solicitud sin aprobar; fallo de integridad sin solicitud, expediente ni detalles parciales. | `tests.test_roles.RollbackAprobacionTests`; `tests.test_traspaso.TraspasoModeloTests`. |
| 3. Sesión | Visitante y los cuatro roles | Abrir paneles sin sesión y después de cerrar sesión. | Redirección 302 al login, sin sesión autenticada. | `tests.test_matriz_roles.MatrizRolesTests.test_sin_sesion_no_se_accede_a_ningun_panel` y `test_logout_revoca_el_acceso_para_todos_los_roles`. |
| 4. Secretaría de grupo | Secretaría de grupo | Listar solicitudes y aprobar una de otra secretaría. | Solo aparecen alumnos asignados; la acción ajena responde 404 y conserva el estado. | `tests.test_roles.AlcanceSecretariaTests`. |
| 5. Administración | Alumno, secretaría y coordinación | Invocar paneles y acciones de otro rol mediante URL o POST. | 403, aunque el formulario envíe un rol diferente. | `tests.test_roles.AccesoPorRolTests`; `tests.test_matriz_roles.MatrizRolesTests.test_acciones_de_otro_rol_se_rechazan_antes_de_modificar_datos`. |
| 6. Coordinación | Coordinador; alumno y secretaría | Dictaminar equivalencias, rechazar con motivo, repetir una transición y abrir expedientes de otro tipo. | Aprobación turnada a Secretaría Académica con dictamen y revisor; rechazo persistido; transición inválida sin cambios; expediente de otro tipo 404 y roles ajenos 403. | Las cinco pruebas de `tests.test_traspaso.TraspasoCoordinacionTests`, más la matriz de cuatro roles. |
| 7. Propiedad de solicitudes y archivos | Alumno ajeno y usuarios autorizados | Cambiar identificadores de documento médico, comprobante y resolución de Traspaso. | Recursos ajenos 404; resolución disponible solo para usuarios autorizados y rechazada si su integridad cambia. | `tests.test_roles.PropiedadDeSolicitudesTests`; `tests.test_traspaso.TraspasoAcademicaTests.test_resolucion_solo_para_quien_puede_ver_el_expediente` y `test_resolucion_alterada_no_se_entrega`. |
| 8. Bitácora y evidencia | Registro automático y coordinación | Crear una solicitud, cambiar su estado y guardar un dictamen; intentar borrar o editar movimientos. | Secuencia de estados documentados, dictamen en comentarios y protección frente a edición o borrado por la aplicación. | `tests.test_seguridad.SeguridadTests`; `tests.test_traspaso.TraspasoCoordinacionTests.test_coordinador_aprueba_y_turna_a_secretaria`; `tests.test_traspaso.TraspasoModeloTests.test_bitacora_es_solo_anexar_en_la_aplicacion`. |

El resultado individual de cada prueba se conserva con su nombre completo
en [`outputs/HEP-08-pruebas-2026-11-10.log`](../outputs/HEP-08-pruebas-2026-11-10.log).
Cada `ok` significa que se cumplieron las comprobaciones del caso, incluidos
los resultados esperados indicados en esta matriz.

## Arquitectura y controles contrastados

- `rol_requerido` exige autenticación y rechaza roles no autorizados. Los
  filtros de las vistas comprueban además propiedad, grupo y tipo de trámite.
- `AuditoriaMiddleware` se ejecuta después de `AuthenticationMiddleware` y
  aporta el usuario a la bitácora; no sustituye al decorador de roles.
- Las operaciones de negocio examinadas usan el ORM. El SQL directo hallado
  en salud y diagnóstico es de lectura; la consulta de tablas utiliza
  parámetros para el nombre de la base.
- Los servicios de Traspaso y solicitudes usan transacciones. La bitácora se
  escribe mediante señales en la misma transacción del cambio de estado.
- La bitácora impide editar o borrar instancias mediante la aplicación. Esto
  no equivale a inmutabilidad frente a una persona con permisos de MySQL.

## Reproducción

Con MySQL disponible y las variables locales configuradas:

```powershell
.\venv\Scripts\python.exe manage.py test tests.test_roles tests.test_matriz_roles tests.test_traspaso tests.test_seguridad --noinput --verbosity 2
```

La revisión adicional de las cuentas existentes abrió diez vistas de alumno,
secretaría, coordinación y administración con respuesta 200. También se
comprobó que la base habitual no tiene migraciones pendientes. El detalle de
la asignación y la matriz de roles está en [`ROLES.md`](ROLES.md).

Estos resultados corresponden al código local evaluado. No constituyen
aprobación académica, prueba de concurrencia ni evaluación integral de
seguridad de producción.
