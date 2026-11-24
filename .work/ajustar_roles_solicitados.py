"""Asigna los roles solicitados; recibe la contraseña por stdin y no la guarda en archivos."""
import os
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.contrib.auth import authenticate
from django.db import transaction
from app.models.usuario import User

datos = json.load(sys.stdin)
with transaction.atomic():
    administrador = User.objects.select_for_update().get(username="angel")
    coordinador = User.objects.select_for_update().get(username="jonsamblu")
    if coordinador.rol != User.Rol.ALUMNO or hasattr(coordinador, "perfil_estudiante"):
        raise RuntimeError("La cuenta a reasignar cambió; revisar antes de modificarla.")
    administrador.rol = User.Rol.ADMINISTRADOR
    administrador.is_active = True
    administrador.set_password(datos["password"])
    administrador.save(update_fields=["rol", "is_active", "password"])
    coordinador.rol = User.Rol.COORDINADOR
    coordinador.save(update_fields=["rol"])
    autenticado = authenticate(username="angel", password=datos["password"])
    if autenticado is None or autenticado.pk != administrador.pk:
        raise RuntimeError("No se pudo validar el acceso del administrador.")

print("Asignación guardada y contraseña administrativa validada.")
print(json.dumps(list(User.objects.order_by("id").values("username", "rol", "is_active")), ensure_ascii=False))
