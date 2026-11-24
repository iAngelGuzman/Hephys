"""Middleware del portal y de la auditoría de cambios."""

from django.utils.cache import patch_cache_control, patch_vary_headers

from app.navegacion import TITULOS_POR_RUTA

from .auditoria import (
    establecer_usuario_actual,
    restablecer_usuario_actual,
)


class AuditoriaMiddleware:
    """
    Debe ir DESPUÉS de ``AuthenticationMiddleware`` en ``settings.MIDDLEWARE``:
    en ese punto ``request.user`` ya está resuelto.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = establecer_usuario_actual(getattr(request, "user", None))
        try:
            return self.get_response(request)
        finally:
            restablecer_usuario_actual(token)


class NavegacionPortalMiddleware:
    encabezado = "X-Hephys-Navegacion"

    def __init__(self, get_response):
        self.get_response = get_response

    def process_view(self, request, view_func, view_args, view_kwargs):
        vista = request.resolver_match.view_name
        request.admite_fragmento_portal = (
            request.method == "GET" and vista in TITULOS_POR_RUTA and not vista.startswith("usuario:")
        )
        request.fragmento_portal = (
            request.admite_fragmento_portal and request.headers.get(self.encabezado) == "1"
        )

    def __call__(self, request):
        respuesta = self.get_response(request)
        if (
            getattr(request, "admite_fragmento_portal", False)
            and respuesta.headers.get("Content-Type", "").startswith("text/html")
        ):
            patch_vary_headers(respuesta, (self.encabezado,))
            if request.fragmento_portal:
                patch_cache_control(respuesta, private=True, no_store=True)
        return respuesta
