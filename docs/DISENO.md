# Diseño institucional de Hephys

Actualización del 9 de noviembre de 2026.

El portal utiliza una identidad azul compartida por alumno, secretaría de
grupo, coordinación y Secretaría Académica. El encabezado coloca el nombre
del sistema a la izquierda y el perfil con cierre de sesión a la derecha.
La barra lateral identifica el rol y destaca la sección activa.

## Componentes y archivos

- `templates/base_documento.html`: HTML, metadatos, Bootstrap, Font Awesome
  y scripts comunes, compartidos por el portal, acceso y registro.
- `templates/base.html`: estructura del portal, encabezado, menú por rol, mensajes,
  contenido y pie institucional. `estudiante/base_alumno.html` hereda esta
  misma estructura, incluida la carga de scripts y los mensajes.
- `templates/topbar.html` y `templates/sidebar.html`: perfil con Dropdown de
  Bootstrap y navegación móvil mediante Offcanvas; enlaces filtrados por rol.
- `app/templatetags/navegacion.py`: define los enlaces y secciones activas de
  todos los perfiles. `templates/componentes/menu_lateral.html` los renderiza
  una sola vez; no hay plantillas de enlaces duplicadas por rol.
- `templates/componentes/marca.html`: marca compartida por encabezado y acceso.
- `public/static/css/institucional.css`: tipografía, tarjetas, formularios,
  tablas, botones, estados y diálogos. Se carga al final para unificar los
  estilos anteriores sin cambiar sus identificadores ni controladores.
- `public/static/css/topbar.css` y `sidebar.css`: encabezado y navegación.
- `usuario/base_auth.html` y `usuario/css/auth.css`: identidad compartida en
  acceso y registro; formulario adaptable y etiquetas asociadas a campos.
- `public/static/vendor/`: Bootstrap 5.3.8 y Font Awesome Free 6.7.2, con
  licencias y recursos locales. No se requiere consultar un CDN al abrir
  las páginas. Los iconos anteriores de Bootstrap Icons se sustituyeron por
  Font Awesome, incluidos los controles para mostrar contraseñas.

Los colores principales son azul marino `#12365c`, azul de acción `#164e83`,
fondo `#f3f6fa` y superficies blancas. Los colores de éxito, advertencia y error
conservan su significado. Los trámites todavía sin formulario se identifican
como Próximamente con un control deshabilitado.

La densidad compacta utiliza encabezado de 64 px y barra lateral de 232 px.
Los espacios comunes se controlan con variables en `css/base.css`, con paneles
de 20 px y separaciones de 16 a 18 px. Se redujeron espacios en tarjetas,
tablas y formularios conservando la tipografía del cuerpo y controles móviles
utilizables. El menú activo se distingue por su fondo, sin borde ni franja
azul lateral.

## Adaptación y accesibilidad

Desde 992 px el menú permanece visible. En tamaños inferiores se abre con el
botón de navegación y ofrece fondo modal, foco controlado y cierre por
teclado mediante Bootstrap. El menú de perfil dispone de etiqueta accesible;
la salida de sesión conserva POST y CSRF.

Las tarjetas cambian entre tres, dos y una columna; las tablas se desplazan
dentro de su contenedor y los filtros se apilan en móvil. Se incluyen enlaces
para saltar al contenido, foco visible, iconos decorativos ocultos a lectores
de pantalla y respeto a la preferencia de movimiento reducido. Estos ajustes
no representan una certificación integral de accesibilidad.

## Comprobación

Se comprobó la respuesta correcta de 20 vistas con datos ficticios y base
aislada: acceso, registro, catálogo, formularios de Inglés y Traspaso, listas
e historiales por rol, expediente de coordinación, usuarios y configuración
de exámenes, periodos, oferta y cupos. Sus recursos estáticos se localizaron
correctamente.

La revisión en navegador cubrió acceso, registro, catálogo y búsqueda,
solicitudes, perfil, panel administrativo, tabla y diálogo de usuarios; se
comprobó el menú móvil a 390 px y la presentación de escritorio. Los datos
ficticios se crearon únicamente en la vista temporal, no en la base habitual.

La suite de regresión posterior al rediseño obtuvo 92 pruebas correctas y una
omitida con el arnés SQLite temporal; la omitida verifica InnoDB y utf8mb4.
La validación MySQL de las 93 pruebas antes del rediseño está registrada en
`docs/HEP-09.md`. `manage.py check` y `collectstatic --noinput` finalizaron
correctamente. No se requieren migraciones de datos por este cambio visual.
