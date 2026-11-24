"""Revisión de solo lectura de paneles por rol con las cuentas existentes."""
import os
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.contrib.messages.storage.fallback import FallbackStorage
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.test import RequestFactory
from django.urls import resolve, reverse
from app.models.usuario import User

PANELES = {
    "alumno": ["solicitud:lista_tramites", "solicitud:solicitar_ingles", "estudiante:mis_solicitudes"],
    "secretaria_grupo": ["secretaria:dashboard", "secretaria:historial_solicitudes"],
    "coordinador": ["coordinacion:dashboard", "coordinacion:historial"],
    "administrador": ["administrador:dashboard", "administrador:control_usuarios", "administrador:solicitudes_pendientes"],
}

records = []
for rol, vistas in PANELES.items():
    cuentas = User.objects.filter(rol=rol, is_active=True).order_by("id")
    if not cuentas.exists():
        records.append({"rol": rol, "estado": "sin cuenta activa"})
        continue
    for cuenta in cuentas:
        for vista in vistas:
            request = RequestFactory().get(reverse(vista))
            request.user = cuenta
            request.resolver_match = resolve(request.path)
            request.session = {}
            request._messages = FallbackStorage(request)
            try:
                respuesta = request.resolver_match.func(request)
                estado = respuesta.status_code
            except Http404:
                estado = 404
            except PermissionDenied:
                estado = 403
            records.append({"rol": rol, "vista": vista, "estado": estado,
                            "perfil_estudiante": hasattr(cuenta, "perfil_estudiante")})
print(json.dumps(records, ensure_ascii=False, indent=2))
Path('.work/auditoria_roles_actual.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
