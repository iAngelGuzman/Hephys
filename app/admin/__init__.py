"""Registro de los modelos en el panel de administración de Django."""

from django.contrib import admin
from django.contrib.auth.models import Group

from . import administrador, estudiante, secretaria, solicitud, usuario  # noqa: F401

# La autorización de Hephys usa User.rol. La migración 0003 eliminó las
# tablas de grupos; auth.admin registra Group por defecto al importarse.
# Retirarlo también del panel evita enlaces y consultas a tablas ausentes.
if admin.site.is_registered(Group):
    admin.site.unregister(Group)

__all__ = ["administrador", "estudiante", "secretaria", "solicitud", "usuario"]
