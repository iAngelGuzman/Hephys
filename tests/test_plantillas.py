from django.test import SimpleTestCase, TestCase


class NavegacionCompartidaTests(SimpleTestCase):
    def test_menu_se_renderiza_sin_descubrimiento_automatico_de_librerias(self):
        """El motor conoce el menú por configuración, sin escanear la app."""
        from types import SimpleNamespace

        from django.conf import settings
        from django.template import Context, Engine
        from django.urls import resolve, reverse

        from app.models.usuario import User

        configuracion = settings.TEMPLATES[0]
        motor = Engine(
            dirs=configuracion["DIRS"],
            app_dirs=False,
            libraries=configuracion["OPTIONS"].get("libraries", {}),
        )
        ruta = reverse("solicitud:lista_tramites")
        contexto = Context({
            "user": User(username="alumno", rol=User.Rol.ALUMNO),
            "request": SimpleNamespace(resolver_match=resolve(ruta)),
        })
        html = motor.get_template("sidebar.html").render(contexto)

        self.assertIn(f'href="{ruta}"', html)
        self.assertIn('aria-current="page"', html)
        self.assertIn("Mis solicitudes", html)
        self.assertNotIn("Control de usuarios", html)

    def test_ruta_superior_en_submenu_anidado(self):
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from django.urls import resolve, reverse

        from app.models.usuario import User

        ruta = reverse("administrador:gestion_cupos")
        request = RequestFactory().get(ruta)
        request.user = User(username="academica", rol=User.Rol.ADMINISTRADOR)
        request.resolver_match = resolve(ruta)

        contenido = render_to_string("base.html", request=request)
        _, ruta_superior = contenido.split('aria-label="Ubicación">', 1)
        ruta_superior, _ = ruta_superior.split("</nav>", 1)

        esperados = [
            f'href="{reverse("inicio_portal")}"',
            f'href="{reverse("administrador:dashboard")}"',
            f'href="{reverse("administrador:configurar_altas_bajas")}"',
            '<span aria-current="page">Gestión de cupos</span>',
        ]
        posiciones = [ruta_superior.index(fragmento) for fragmento in esperados]
        self.assertEqual(posiciones, sorted(posiciones))
        self.assertEqual(ruta_superior.count('aria-current="page"'), 1)
        self.assertRegex(contenido, r'class="menu-item [^"]*\bactivo\b[^"]*" aria-current="location"')


class PlantillasTests(TestCase):
    """Django no entiende una etiqueta {{ }} o {% %} partida en dos líneas:
    la muestra tal cual en la página. Esto lo detecta en todas las plantillas."""

    def test_ninguna_etiqueta_partida_en_varias_lineas(self):
        import re
        from pathlib import Path

        from django.conf import settings

        partida = re.compile(r"\{\{[^}]*\n[^}]*\}\}|\{%[^%]*\n[^%]*%\}")
        rotas = [
            f"{ruta.relative_to(settings.BASE_DIR)}:{texto[:m.start()].count(chr(10)) + 1}"
            for ruta in Path(settings.BASE_DIR).glob("**/templates/**/*.html")
            if "venv" not in ruta.parts
            for texto in [ruta.read_text(encoding="utf-8")]
            for m in partida.finditer(texto)
        ]
        self.assertEqual(rotas, [])

    def test_ningun_atributo_html_fuera_de_su_etiqueta(self):
        """Detecta un atributo suelto como texto (p. ej. si se borró el "<a")."""
        import re
        from html.parser import HTMLParser
        from pathlib import Path

        from django.conf import settings

        class Revisor(HTMLParser):
            def __init__(self):
                super().__init__()
                self.sueltos = []

            def handle_data(self, data):
                if re.search(r'\b(href|class|src|type|name|id)="', data):
                    self.sueltos.append(self.getpos()[0])

        problemas = []
        for ruta in Path(settings.BASE_DIR).glob("**/templates/**/*.html"):
            if "venv" in ruta.parts:
                continue
            texto = re.sub(
                r"\{%.*?%\}|\{\{.*?\}\}|\{#.*?#\}",
                "",
                ruta.read_text(encoding="utf-8"),
                flags=re.S,
            )
            revisor = Revisor()
            revisor.feed(texto)
            problemas += [
                f"{ruta.relative_to(settings.BASE_DIR)} (~línea {linea})"
                for linea in revisor.sueltos
            ]
        self.assertEqual(problemas, [])
