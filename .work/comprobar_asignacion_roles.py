"""Comprueba las cuentas reales sin modificar sus datos; contraseña por stdin."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.contrib.auth import authenticate
from django.contrib.messages.storage.fallback import FallbackStorage
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory
from django.urls import resolve, reverse
from app.models.usuario import User

datos = json.load(sys.stdin)
esperados = {
    "angel": "administrador",
    "jonsamblu": "coordinador",
    "caquiroz": "secretaria_grupo",
    "S23021466": "alumno",
}
paneles = {
    "alumno": "solicitud:lista_tramites",
    "secretaria_grupo": "secretaria:dashboard",
    "coordinador": "coordinacion:dashboard",
    "administrador": "administrador:dashboard",
}
administrador = authenticate(username="angel", password=datos["password"])
assert administrador is not None and administrador.rol == "administrador"
assert administrador.is_staff and administrador.is_superuser
resultados = []
for nombre, rol in esperados.items():
    cuenta = User.objects.get(username=nombre)
    assert cuenta.rol == rol and cuenta.is_active, nombre
    for propietario, panel in paneles.items():
        request = RequestFactory().get(reverse(panel))
        request.user = cuenta
        request.resolver_match = resolve(request.path)
        request.session = {}
        request._messages = FallbackStorage(request)
        try:
            estado = request.resolver_match.func(request).status_code
        except PermissionDenied:
            estado = 403
        assert estado == (200 if propietario == rol else 403), (nombre, panel, estado)
        resultados.append({"usuario": nombre, "rol": rol, "panel": propietario, "estado": estado})
print("Autenticación de angel y acceso administrativo: correctos.")
print("Asignaciones activas: " + json.dumps(esperados, ensure_ascii=False))
print("Matriz de las cuentas reales: 16 comprobaciones correctas (4 accesos propios y 12 denegados).")
Path(".work/verificacion_asignacion_roles.json").write_text(
    json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8"
)
