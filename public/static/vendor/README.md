# Bibliotecas de interfaz

Los recursos se sirven desde el proyecto con Django staticfiles; no se
requiere conexión a un CDN durante el uso del portal.

- Bootstrap 5.3.8: CSS, JavaScript bundle con Popper y mapas de fuentes.
  Distribución: https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/
  Documentación: https://getbootstrap.com/docs/5.3/
  Licencia MIT en bootstrap/LICENSE.
- Font Awesome Free 6.7.2: CSS base, estilo Solid y fuentes WOFF2 y TTF.
  Distribución: https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.7.2/
  Documentación: https://docs.fontawesome.com/web/setup/host-yourself/webfonts
  Licencias en fontawesome/LICENSE.txt; se conservan sus avisos originales.
- DataTables 3.1.5: biblioteca de tablas e integración con Bootstrap 5.
  Distribución: https://cdn.datatables.net/3.1.5/
  Licencia MIT en datatables/LICENSE.

Para actualizar una biblioteca, sustituir juntos sus estilos, scripts y
fuentes, y volver a ejecutar `python manage.py collectstatic --noinput`.
