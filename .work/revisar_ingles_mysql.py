"""Comprobación de solo lectura del esquema y el formulario en la base configurada."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.apps import apps
from django.contrib.messages.storage.fallback import FallbackStorage
from django.db import connection
from django.test import RequestFactory
from django.urls import resolve
from app.models.solicitud import ComprobanteIngles, Solicitud
from app.models.usuario import User
from app.views.tramites import solicitar_ingles

differences = {}
with connection.cursor() as cursor:
    tables = set(connection.introspection.table_names(cursor))
    for model in apps.get_app_config("app").get_models():
        if not model._meta.managed or model._meta.proxy:
            continue
        table = model._meta.db_table
        if table not in tables:
            differences[table] = ["tabla ausente"]
            continue
        actual = {c.name for c in connection.introspection.get_table_description(cursor, table)}
        missing = sorted({f.column for f in model._meta.local_fields} - actual)
        if missing:
            differences[table] = missing
print("Diferencias de esquema:", differences)
assert not differences
list(Solicitud.objects.all()[:1])
list(ComprobanteIngles.objects.all()[:1])
alumno = User.objects.filter(
    rol="alumno", is_active=True, perfil_estudiante__isnull=False
).first()
if alumno is not None:
    request = RequestFactory().get("/solicitudes/ingles/")
    request.user = alumno
    request.resolver_match = resolve(request.path)
    request.session = {}
    request._messages = FallbackStorage(request)
    response = solicitar_ingles(request)
    print("Formulario de Inglés con la base en uso:", response.status_code)
    assert response.status_code == 200
else:
    print("No hay alumno activo con perfil para comprobar el formulario en esta base.")
