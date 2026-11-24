"""Comprueba navegación e inicio de sesión mediante HTTP en el MySQL de pruebas."""

import os
from http.cookiejar import CookieJar
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.conf import settings

settings.SECURE_SSL_REDIRECT = False
settings.SESSION_COOKIE_SECURE = False
settings.CSRF_COOKIE_SECURE = False
settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

import django

django.setup()

from django.core.management import call_command
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from django.urls import reverse
from tests.test_matriz_roles import MatrizRolesTests


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class RolesPorHTTP(StaticLiveServerTestCase):
    CLAVE = MatrizRolesTests.CLAVE
    PANELES = MatrizRolesTests.PANELES
    RUTAS = {
        "alumno": ("solicitud:solicitar_ingles", "solicitud:solicitar_traspaso",
                   "estudiante:mis_solicitudes"),
        "secretaria_grupo": ("secretaria:historial_solicitudes",),
        "coordinador": ("coordinacion:historial",),
        "administrador": ("administrador:control_usuarios", "administrador:solicitudes_pendientes",
                          "administrador:historial_solicitudes", "administrador:configurar_altas_bajas",
                          "administrador:configurar_examenes", "administrador:gestion_cupos"),
    }

    def setUp(self):
        MatrizRolesTests.setUpTestData.__func__(self)

    def respuesta(self, navegador, nombre, datos=None, token=None):
        ruta = reverse(nombre)
        headers = {"X-CSRFToken": token} if token else {}
        request = Request(
            self.live_server_url + ruta,
            data=urlencode(datos).encode() if datos is not None else None,
            headers=headers,
        )
        try:
            with navegador.open(request, timeout=10) as respuesta:
                return respuesta.status, urlsplit(respuesta.url).path
        except HTTPError as error:
            with error:
                return error.code, ruta

    def test_login_navegacion_permisos_y_cierre_por_http(self):
        login = reverse("usuario:login")
        for rol, panel in self.PANELES.items():
            with self.subTest(rol=rol):
                cookies = CookieJar()
                navegador = build_opener(HTTPCookieProcessor(cookies))
                self.assertEqual(self.respuesta(navegador, panel), (200, login))
                token = next(cookie.value for cookie in cookies if cookie.name == "csrftoken")
                identificador = "s24000900" if rol == "alumno" else self.cuentas[rol].username
                datos = {"matricula": identificador, "password": self.CLAVE}
                self.assertEqual(self.respuesta(navegador, "usuario:login", datos, token),
                                 (200, reverse(panel)))
                permitidas = prohibidas = 0
                for destino in self.PANELES.values():
                    estado = 200 if destino == panel else 403
                    self.assertEqual(self.respuesta(navegador, destino), (estado, reverse(destino)))
                    prohibidas += estado == 403
                for destino in self.RUTAS[rol]:
                    self.assertEqual(self.respuesta(navegador, destino), (200, reverse(destino)))
                    permitidas += 1
                token = next(cookie.value for cookie in cookies if cookie.name == "csrftoken")
                self.assertEqual(self.respuesta(navegador, "usuario:logout", {}, token), (200, login))
                self.assertEqual(self.respuesta(navegador, panel), (200, login))
                print(f"{rol}: inicio y cierre correctos, {permitidas + 1} páginas permitidas, "
                      f"{prohibidas} paneles ajenos rechazados", flush=True)


if __name__ == "__main__":
    call_command("test", "verificar_roles_http.RolesPorHTTP", "tests.test_ingles", "tests.test_ingles_panel",
                 "tests.test_traspaso", "tests.test_roles", interactive=False, verbosity=1)
