"""Menú lateral y ruta superior del portal."""

from django import template
from django.urls import reverse

from app.navegacion import MENUS, PAGINA_INICIO_POR_ROL, SUBSECCIONES, TITULOS_POR_RUTA


register = template.Library()


def _vista_actual(context):
    match = getattr(context.get("request"), "resolver_match", None)
    return match.view_name if match else None


@register.simple_tag(takes_context=True)
def titulo_pagina(context, vista=None):
    return TITULOS_POR_RUTA.get(vista or _vista_actual(context), "Portal de trámites")


def _ruta_actual(context):
    vista = _vista_actual(context)
    if not vista:
        return []

    ruta = [vista]
    while vista in SUBSECCIONES:
        _, vista = SUBSECCIONES[vista]
        ruta.append(vista)
    return ruta[::-1]


@register.inclusion_tag("componentes/menu_lateral.html", takes_context=True)
def menu_lateral(context):
    rol = getattr(context.get("user"), "rol", None)
    ruta = _ruta_actual(context)
    return {
        "elementos": [
            {
                "etiqueta": etiqueta,
                "icono": icono,
                "url": reverse(destino),
                "activo": bool(ruta) and destino == ruta[0],
                "actual": bool(ruta) and destino == ruta[-1],
            }
            for etiqueta, icono, destino in MENUS.get(rol, ())
        ],
    }


@register.inclusion_tag("componentes/ruta_institucional.html", takes_context=True)
def ruta_institucional(context):
    usuario = context.get("user")
    rol = getattr(usuario, "rol", None)
    inicio = PAGINA_INICIO_POR_ROL.get(rol)
    ruta = _ruta_actual(context)
    secciones = {destino for _, _, destino in MENUS.get(rol, ())}
    elementos = [{"etiqueta": "Portal institucional", "url": reverse("inicio_portal")}]
    if inicio:
        elementos.append({
            "etiqueta": usuario.get_rol_display(),
            "url": "" if ruta == [inicio] else reverse(inicio),
        })

    if ruta and ruta[0] in secciones:
        for vista in ruta:
            if vista == inicio and len(ruta) > 1:
                continue
            actual = vista == ruta[-1]
            elementos.append({
                "etiqueta": TITULOS_POR_RUTA[vista],
                "url": "" if actual else reverse(vista),
                "actual": actual,
            })

    return {"elementos": elementos}
