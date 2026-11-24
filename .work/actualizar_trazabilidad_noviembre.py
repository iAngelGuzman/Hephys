from pathlib import Path
import re

path = Path("TABLERO.md")
source = path.read_text(encoding="utf-8")
rows = {
    "01": ("Agosto", "🟡", "El README y la guía distinguen el prototipo React de la base Django recibida.", "Vincular el informe de auditoría y la versión comparada."),
    "02": ("Septiembre", "✅", "Flujos de Inglés y Traspaso documentados en Semana 3 y 4. Los dos módulos tienen implementación en el repositorio.", "Confirmar criterios académicos con los responsables."),
    "03": ("Septiembre", "✅", "Historia de Usuario y Casos de Abuso documentados en los archivos de apoyo de Semanas corregidas.", "Vincular los escenarios con sus pruebas al preparar la evidencia de tesis."),
    "05": ("Terminados", "✅", "Django ORM y mysqlclient en `config/database.py`. Pruebas de conexión, persistencia y rollback.", "Vincular la evidencia técnica a la tarjeta."),
    "06": ("Terminados", "✅", "21 tablas InnoDB comprobadas en MySQL 8.0.46. Las migraciones 0004 y 0005 agregan comprobantes, dictámenes, resoluciones y Traspaso.", "El volcado de referencia `database/hephys_db.sql` conserva el esquema previo a la migración 0005."),
    "08": ("Terminados", "✅", "Arquitectura Django, cuatro roles, filtros por ámbito y bitácora. 36 pruebas dirigidas en MySQL y 8/8 puntos marcados en Trello.", "Evidencia en [docs/HEP-08.md](docs/HEP-08.md)."),
    "09": ("Terminados", "✅", "Formulario de Inglés, comprobante PDF válido de hasta 5 MB, almacenamiento privado, UUID, SHA-256 y descarga autorizada.", "4/4 puntos marcados en Trello. Evidencia en [docs/HEP-09.md](docs/HEP-09.md)."),
    "10": ("Tareas", "🟡", "Panel, dictamen, historial, bitácora y resolución PDF con descarga privada y huella SHA-256. Una aprobación repetida conserva el PDF.", "Vence el 20 de noviembre. Trello registra 0/4. Acordar si la resolución requiere cifrado, firma digital o ambos."),
    "11": ("Tareas", "📄", "El README y ESTRUCTURA.md documentan la arquitectura que debe reflejar el capítulo 3.", "Vence el 27 de noviembre. Integrar diagramas y flujos, versionar el capítulo y registrar la entrega."),
    "12": ("Tareas", "🟡", "Los modelos `Traspaso` y `DetalleTraspaso` agrupan el expediente y materias. Las pruebas cubren creación, duplicados, restricciones y rollback.", "Vence el 11 de diciembre. Confirmar reglas académicas de equivalencia y vincular el diagrama y las pruebas. Trello registra 0/4."),
    "13": ("Tareas", "🟡", "Panel de coordinación, revisión de equivalencias y resolución final de Secretaría Académica. Pruebas de permisos y transiciones en `tests/test_traspaso.py`.", "Confirmar la matriz de permisos y transiciones con los responsables académicos. Trello registra 0/4."),
    "15": ("Tareas", "🟡", "Bitácora de cambios de estado, filtros de ámbito y descarga protegida de la resolución. Las pruebas cubren acceso ajeno y archivo alterado.", "Vincular los resultados al checklist y verificar el alcance de todos los expedientes. Trello registra 0/4."),
    "20": ("Tareas", "🟡", "Inglés y Traspaso tienen pruebas de rollback. La bitácora registra los cambios de estado y los servicios usan bloqueos de filas.", "Falta ejecutar pruebas de concurrencia y elaborar el informe de auditoría."),
}
for number, values in rows.items():
    pattern = rf"^(\| \*\*\[HEP-{number}\][^|]+\|).+$"
    source, matches = re.subn(pattern, lambda m: m[1] + " " + " | ".join(values) + " |", source, flags=re.M)
    assert matches == 1, number

start = source.index("## Inconsistencias detectadas")
end = source.index("## Reglas para mantener", start)
source = source[:start] + """## Cambios documentados hasta el 14 de noviembre

- El 6 de noviembre, HEP-05 y HEP-06 se ajustaron a Django ORM y MySQL. Las migraciones 0004 y 0005 incorporaron después comprobantes de Inglés, campos de resolución y el esquema de Traspaso.
- El 10 de noviembre se registraron 36 pruebas de HEP-08. En ese momento Trello mostraba seis de ocho verificaciones. El 14 de noviembre la tarjeta figura en Terminados con los ocho puntos marcados.
- HEP-09 pasó de En Revisión a Terminados. Su checklist tiene cuatro puntos marcados.
- HEP-10 y HEP-12, HEP-13 y HEP-15 tienen código y pruebas. Las tarjetas siguen en Tareas con criterios pendientes de documentar o confirmar.
- Los capítulos 1 y 2 figuran En Revisión. El capítulo 3 es la siguiente entrega académica.

""" + source[end:]
path.write_text(source, encoding="utf-8")
