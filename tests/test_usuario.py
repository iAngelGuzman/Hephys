"""Pruebas del acceso, registro y recuperación de contraseña."""

from urllib.parse import urlsplit

from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from app.controllers.limite_intentos import MAXIMO_INTENTOS_POR_IP, MAXIMO_INTENTOS_POR_USUARIO
from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.usuario import User
from app.views.autenticacion import COOKIE_USUARIO_RECORDADO, VIGENCIA_USUARIO_RECORDADO

SIN_MANIFEST = {
    "STORAGES": {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
}


@override_settings(**SIN_MANIFEST)
class LimiteIntentosTests(TestCase):
    def setUp(self):
        cache.clear()
        User.objects.create_user("secre", password="Clave12345!", rol=User.Rol.SECRETARIA_GRUPO)

    def _intentar(self, password="mala", **encabezados):
        return self.client.post(
            reverse("usuario:login"), {"matricula": "secre", "password": password}, **encabezados
        )

    def test_bloquea_por_ip_despues_de_varios_intentos(self):
        for _ in range(MAXIMO_INTENTOS_POR_IP):
            self._intentar()
        respuesta = self._intentar(password="Clave12345!")
        self.assertContains(respuesta, "Demasiados intentos fallidos.", status_code=429)
        self.assertNotContains(respuesta, "auth-form--credenciales-invalidas", status_code=429)

    def test_errores_de_acceso_se_muestran_en_el_formulario(self):
        url = reverse("usuario:login")
        vacio = self.client.post(url, {})
        self.assertContains(vacio, "Ingresa tu usuario y contraseña.", count=1)
        self.assertContains(vacio, 'role="alert"', count=1)
        self.assertContains(vacio, 'aria-describedby="error-acceso"', count=2)

        incompleto = self.client.post(url, {"matricula": "secre"})
        self.assertContains(incompleto, "Escribe tu contraseña.")
        self.assertContains(incompleto, 'aria-describedby="error-acceso"', count=1)
        self.assertContains(incompleto, 'value="secre"')
        self.assertNotContains(incompleto, "alert-danger")
        self.assertContains(incompleto, 'id="error-acceso"', count=1)
        contenido = incompleto.content.decode()
        self.assertLess(
            contenido.index("</h1>"),
            contenido.index('id="error-acceso"'),
        )
        self.assertLess(
            contenido.index('id="error-acceso"'),
            contenido.index('for="id_matricula"'),
        )

        incorrecto = self._intentar(password="clave-incorrecta-de-prueba")
        self.assertContains(incorrecto, "Usuario y/o contraseña incorrectos.")
        self.assertContains(incorrecto, 'class="auth-error-text" role="alert"')
        self.assertContains(incorrecto, "auth-form--credenciales-invalidas")
        self.assertNotContains(incorrecto, "alert-danger")
        self.assertNotContains(incorrecto, "clave-incorrecta-de-prueba")

    def test_cambiar_x_forwarded_for_no_evita_el_bloqueo(self):
        for numero in range(MAXIMO_INTENTOS_POR_IP):
            self._intentar(HTTP_X_FORWARDED_FOR=f"10.0.0.{numero}")
        self.assertEqual(self._intentar(HTTP_X_FORWARDED_FOR="10.0.0.99").status_code, 429)

    def test_bloquea_por_usuario_aunque_cambie_la_ip(self):
        for numero in range(MAXIMO_INTENTOS_POR_USUARIO):
            self._intentar(HTTP_CF_CONNECTING_IP=f"10.0.1.{numero}")
        self.assertEqual(
            self._intentar(password="Clave12345!", HTTP_CF_CONNECTING_IP="10.0.2.1").status_code,
            429,
        )

    def test_login_correcto_limpia_los_intentos(self):
        for _ in range(MAXIMO_INTENTOS_POR_IP - 1):
            self._intentar()
        self.assertEqual(self._intentar(password="Clave12345!").status_code, 302)
        self.client.logout()
        self.assertEqual(self._intentar().status_code, 200)

    def test_recordar_usuario_conserva_el_identificador_despues_de_cerrar_sesion(self):
        url = reverse("usuario:login")
        datos = {"matricula": "secre", "password": "Clave12345!"}
        respuesta = self.client.post(url, {**datos, "recordar_usuario": "on"})
        self.assertEqual(respuesta.status_code, 302)
        cookie = respuesta.cookies[COOKIE_USUARIO_RECORDADO]
        self.assertEqual(cookie["path"], url)
        self.assertEqual(cookie["max-age"], VIGENCIA_USUARIO_RECORDADO)
        self.assertTrue(cookie["httponly"])
        self.assertNotIn(datos["password"], cookie.value)

        self.client.post(reverse("usuario:logout"))
        formulario = self.client.get(url).context["form"]
        self.assertEqual(formulario["matricula"].value(), "secre")
        self.assertTrue(formulario["recordar_usuario"].value())
        self.assertIsNone(formulario["password"].value())

        respuesta = self.client.post(url, datos)
        self.assertEqual(respuesta.cookies[COOKIE_USUARIO_RECORDADO]["max-age"], 0)
        self.client.post(reverse("usuario:logout"))
        formulario = self.client.get(url).context["form"]
        self.assertEqual(formulario["matricula"].value(), "")
        self.assertFalse(formulario["recordar_usuario"].value())

    def test_recordar_usuario_no_guarda_identificador_si_falla_el_acceso(self):
        respuesta = self.client.post(reverse("usuario:login"), {
            "matricula": "secre", "password": "incorrecta", "recordar_usuario": "on",
        })
        self.assertNotIn(COOKIE_USUARIO_RECORDADO, respuesta.cookies)


@override_settings(**SIN_MANIFEST)
class RegistroAlumnoTests(TestCase):
    def test_registro_muestra_errores_del_campo_y_confirma_el_alta(self):
        secretaria = Secretaria.objects.create(user=User.objects.create_user(
            "secretaria", rol=User.Rol.SECRETARIA_GRUPO,
        ))
        url = reverse("usuario:registrar_alumno")
        datos = {
            "nombres": "Ana",
            "apellido_paterno": "Pérez",
            "apellido_materno": "López",
            "matricula": "S24000231",
            "semestre": 3,
            "carrera": Estudiante.ProgramaEducativo.LIS,
            "secretaria": secretaria.pk,
            "password": "Bosque.Laguna.52",
            "email": "ana@example.invalid",
        }

        invalido = self.client.post(url, {**datos, "matricula": "S123"})
        self.assertContains(invalido, 'id="id_matricula_error"')
        self.assertContains(invalido, 'aria-describedby="id_matricula_error"')
        self.assertContains(invalido, 'href="#id_matricula"')
        self.assertContains(invalido, "La matrícula debe tener 9 caracteres")
        self.assertNotContains(invalido, datos["password"])
        self.assertFalse(Estudiante.objects.filter(matricula=datos["matricula"]).exists())

        exito = self.client.post(url, datos)
        self.assertContains(exito, "Cuenta creada.")
        self.assertContains(exito, f'href="{reverse("usuario:login")}"')
        estudiante = Estudiante.objects.get(matricula=datos["matricula"])
        self.assertEqual(estudiante.user.email, datos["email"])


@override_settings(
    **SIN_MANIFEST,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PASSWORD_RESET_ORIGIN="https://hephys.example.invalid",
)
class RecuperacionContrasenaTests(TestCase):
    def setUp(self):
        cache.clear()
        self.usuario = User.objects.create_user(
            "personal_prueba",
            email="personal@example.invalid",
            password="Contraseña.Vigente.44",
            rol=User.Rol.SECRETARIA_GRUPO,
        )
        Secretaria.objects.create(user=self.usuario)
        self.url = reverse("usuario:recuperar_contrasena")
        self.datos = {"matricula": self.usuario.username, "email": self.usuario.email}

    def test_enlace_permite_actualizar_la_contrasena_solo_una_vez(self):
        self.assertContains(self.client.get(reverse("usuario:login")), "Olvidé mi contraseña")
        self.assertRedirects(self.client.post(self.url, self.datos), reverse("usuario:recuperacion_enviada"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.usuario.email])
        enlace = next(linea for linea in mail.outbox[0].body.splitlines() if linea.startswith("https://"))
        destino = urlsplit(enlace)
        self.assertEqual(destino.netloc, "hephys.example.invalid")

        confirmacion = self.client.get(destino.path, follow=True)
        self.assertTrue(confirmacion.context["validlink"])
        formulario = confirmacion.redirect_chain[-1][0]
        corta = {"new_password1": "123", "new_password2": "123"}
        self.assertTrue(self.client.post(formulario, corta).context["form"].errors)

        nueva = "Bosque.Horizonte.78"
        datos = {"new_password1": nueva, "new_password2": nueva}
        self.assertRedirects(self.client.post(formulario, datos), reverse("usuario:recuperacion_completa"))
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(nueva))
        self.assertFalse(self.client.get(destino.path).context["validlink"])
        self.assertRedirects(
            self.client.post(reverse("usuario:login"), {"matricula": self.usuario.username, "password": nueva}),
            reverse("secretaria:dashboard"),
        )

    def test_correo_incorrecto_y_cuenta_inactiva_reciben_el_mismo_aviso(self):
        for cambios in ({"email": "otro@example.invalid"}, {"matricula": "otra_cuenta"}):
            self.assertRedirects(
                self.client.post(self.url, {**self.datos, **cambios}), reverse("usuario:recuperacion_enviada")
            )
        self.usuario.is_active = False
        self.usuario.save(update_fields=["is_active"])
        self.assertRedirects(self.client.post(self.url, self.datos), reverse("usuario:recuperacion_enviada"))
        self.assertEqual(mail.outbox, [])

    def test_solicitar_repetidamente_no_envia_otro_mensaje(self):
        for _intento in range(3):
            self.assertRedirects(self.client.post(self.url, self.datos), reverse("usuario:recuperacion_enviada"))
        self.assertEqual(len(mail.outbox), 1)

    def test_enlace_vencido_no_abre_el_formulario(self):
        url = reverse("usuario:nueva_contrasena", kwargs={
            "uidb64": urlsafe_base64_encode(force_bytes(self.usuario.pk)),
            "token": default_token_generator.make_token(self.usuario),
        })
        with self.settings(PASSWORD_RESET_TIMEOUT=-1):
            respuesta = self.client.get(url)
        self.assertFalse(respuesta.context["validlink"])
        self.assertContains(respuesta, "Solicitar otro enlace")
