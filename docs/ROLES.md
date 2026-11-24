# Verificación de roles de Hephys

Revisión del 9 de noviembre de 2026.

La autorización del portal depende de `usuarios.rol` y de los filtros de
propiedad y ámbito de cada vista. Los roles no son una jerarquía: disponer
del rol de Secretaría Académica no permite usar las rutas de otro perfil.

| Rol | Acceso y acciones | Configuración necesaria |
|---|---|---|
| Alumno | Catálogo, solicitudes propias, formulario de Inglés y Traspaso, historial y documentos propios. | Cuenta activa con perfil Estudiante y secretaría asignada. |
| Secretaría de grupo | Lista e historial de sus alumnos; aprobación y rechazo dentro de su ámbito, salvo Inglés. | Cuenta activa con perfil Secretaria. |
| Coordinación | Consulta y dictamen inicial de equivalencias de Traspaso; rechazo o envío a Secretaría Académica. No accede a expedientes de otros tipos de trámite. | Cuenta activa con `rol=coordinador`. No utiliza un perfil adicional. |
| Secretaría Académica | Configuración de periodos, oferta, exámenes y cupos; gestión de secretarías; dictamen final de Inglés; revisión y resolución final de Traspaso después de coordinación. | Cuenta activa con `rol=administrador`. |

El administrador técnico de Django en `/admin/` es un acceso diferente:
requiere los indicadores administrativos de Django; los permisos de los
modelos de Hephys se conceden al superusuario activo. No depende de los
grupos de Django y no debe confundirse con el portal `/administrador/`.

## Cobertura automática

`tests/test_matriz_roles.py` añade once pruebas transversales con cuentas
ficticias y perfiles completos:

- Inicio de sesión y redirección al panel de los cuatro roles. Para el alumno
  se comprueba el acceso mediante matrícula sin distinguir mayúsculas.
- Matriz de cuatro roles por cuatro paneles: el propio responde 200 y los
  restantes responden 403.
- Acciones POST de otro rol rechazadas, aunque el formulario intente enviar
  un rol distinto.
- Paneles inaccesibles sin sesión y acceso revocado tras cerrar sesión.
- Cuentas deshabilitadas sin acceso y rechazo de elevación de rol durante login.
- Destinos externos de `next` ignorados al iniciar sesión.
- Navegación parcial: cada rol recibe solo su contenido y los fragmentos
  respetan los mismos permisos.

La caché del límite de intentos se aísla en memoria en esta clase de pruebas;
no se modifica la configuración real. Las pruebas anteriores de roles,
Inglés, dictámenes, Traspaso, usuarios y administrador complementan la matriz
con propiedad de expedientes, descargas, transiciones válidas e inválidas,
rollback y controles de integridad.

```powershell
.\venv\Scripts\python.exe manage.py test tests.test_matriz_roles tests.test_roles tests.test_ingles tests.test_ingles_panel tests.test_traspaso tests.test_admin --noinput
.\venv\Scripts\python.exe manage.py test --noinput
```

## Estado de las cuentas en la base habitual

Después de la auditoría inicial se aplicó la asignación solicitada: se mantuvo
la cuenta administrativa y se reasignó a Coordinación la cuenta que figuraba
como alumno sin perfil Estudiante. Se conservaron el alumno con su perfil
académico y su secretaría, y la cuenta de Secretaría de grupo con su perfil.
La contraseña administrativa se actualizó mediante Django; no se guarda en
este documento ni en el código.

La comprobación posterior a la asignación, con las cuentas reales de MySQL,
confirmó lo siguiente:

- Los cuatro roles tienen una cuenta activa y su asignación coincide con la
  solicitada. La autenticación de la cuenta administrativa con la contraseña
  indicada funciona y conserva el acceso al administrador de Django.
- Las diez pantallas consultadas, incluidos Inglés, Coordinación y control
  de usuarios, respondieron 200.
- La matriz de cuatro cuentas por cuatro paneles pasó las 16 comprobaciones:
  cuatro accesos al panel propio (200) y doce accesos a paneles ajenos
  rechazados (403).
- El alumno conserva su perfil y secretaría asignada. No hay alumnos activos
  sin perfil Estudiante ni secretarías activas sin su perfil correspondiente.
- No hay migraciones pendientes ni valores de rol fuera del catálogo.

La suite completa ejecutada contra una base de pruebas MySQL terminó con
128 pruebas correctas y sin incidencias en la comprobación de Django (23 de
noviembre de 2026). Las verificaciones de las cuentas reales fueron de solo
lectura; no crearon solicitudes ni modificaron datos académicos.
