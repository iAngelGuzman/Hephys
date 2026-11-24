"""Verificación transversal de autenticación y autorización de los cuatro roles."""
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.usuario import User


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class MatrizRolesTests(TestCase):
    CLAVE = "ClaveParaPruebas2026!"
    PANELES = {
        User.Rol.ALUMNO: "solicitud:lista_tramites",
        User.Rol.SECRETARIA_GRUPO: "secretaria:dashboard",
        User.Rol.COORDINADOR: "coordinacion:dashboard",
        User.Rol.ADMINISTRADOR: "administrador:dashboard",
    }

    @classmethod
    def setUpTestData(cls):
        cls.cuentas = {
            rol: User.objects.create_user(
                username=f"matriz_{rol}", password=cls.CLAVE, rol=rol,
                first_name="Cuenta de prueba",
            )
            for rol in cls.PANELES
        }
        secretaria = Secretaria.objects.create(user=cls.cuentas[User.Rol.SECRETARIA_GRUPO])
        Estudiante.objects.create(
            user=cls.cuentas[User.Rol.ALUMNO], nombres="Alumno", apellido_paterno="Prueba",
            apellido_materno="Roles", matricula="S24000900",
            carrera=Estudiante.ProgramaEducativo.LIS, semestre=3,
            secretaria=secretaria, numero_bajas=0,
        )

    def setUp(self):
        cache.clear()

    def _identificador(self, rol):
        return "s24000900" if rol == User.Rol.ALUMNO else self.cuentas[rol].username

    def test_login_de_cada_rol_abre_su_panel(self):
        for rol, panel in self.PANELES.items():
            with self.subTest(rol=rol):
                self.client.logout()
                respuesta = self.client.post(reverse("usuario:login"), {
                    "matricula": self._identificador(rol), "password": self.CLAVE,
                })
                self.assertRedirects(respuesta, reverse(panel))
                self.assertEqual(int(self.client.session["_auth_user_id"]), self.cuentas[rol].pk)

    def test_paneles_permitidos_y_prohibidos_para_cada_rol(self):
        for rol, cuenta in self.cuentas.items():
            self.client.force_login(cuenta)
            for propietario, panel in self.PANELES.items():
                with self.subTest(rol=rol, panel=panel):
                    respuesta = self.client.get(reverse(panel))
                    self.assertEqual(respuesta.status_code, 200 if rol == propietario else 403)

    def test_perfil_muestra_nombre_completo_o_usuario(self):
        admin = self.cuentas[User.Rol.ADMINISTRADOR]
        admin.first_name = ""
        admin.last_name = ""
        admin.save(update_fields=["first_name", "last_name"])
        nombres = {
            User.Rol.ALUMNO: "Alumno Prueba Roles",
            User.Rol.ADMINISTRADOR: admin.username,
            User.Rol.SECRETARIA_GRUPO: "Cuenta de prueba",
            User.Rol.COORDINADOR: "Cuenta de prueba",
        }
        for rol, nombre in nombres.items():
            with self.subTest(rol=rol):
                self.client.force_login(self.cuentas[rol])
                respuesta = self.client.get(reverse(self.PANELES[rol]))
                self.assertContains(
                    respuesta, f'<strong class="profile-name text-truncate">{nombre}</strong>', html=True
                )
                self.assertContains(respuesta, f'aria-label="Abrir perfil de {nombre}"')

    def test_acciones_de_otro_rol_se_rechazan_antes_de_modificar_datos(self):
        acciones = (
            (User.Rol.ALUMNO, "solicitud:solicitar_ingles", []),
            (User.Rol.SECRETARIA_GRUPO, "secretaria:aprobar_solicitud", [999999]),
            (User.Rol.COORDINADOR, "coordinacion:aprobar_traspaso", [999999]),
            (User.Rol.ADMINISTRADOR, "administrador:crear_secretaria", []),
        )
        for rol, cuenta in self.cuentas.items():
            self.client.force_login(cuenta)
            for propietario, accion, args in acciones:
                if rol == propietario:
                    continue
                with self.subTest(rol=rol, accion=accion):
                    respuesta = self.client.post(reverse(accion, args=args), {"rol": propietario})
                    self.assertEqual(respuesta.status_code, 403)

    def test_sin_sesion_no_se_accede_a_ningun_panel(self):
        for panel in self.PANELES.values():
            with self.subTest(panel=panel):
                respuesta = self.client.get(reverse(panel))
                self.assertEqual(respuesta.status_code, 302)
                self.assertTrue(respuesta["Location"].startswith(reverse("usuario:login")))

    def test_navegacion_parcial_entrega_solo_el_contenido_para_cada_rol(self):
        for rol, panel in self.PANELES.items():
            with self.subTest(rol=rol):
                cuenta = self.cuentas[rol]
                self.client.force_login(cuenta)
                url = reverse(panel)
                completa = self.client.get(url)
                fragmento = self.client.get(url, headers={"X-Hephys-Navegacion": "1"})

                self.assertContains(completa, '<header class="topbar ')
                self.assertContains(fragmento, 'id="contenido-principal"')
                self.assertContains(fragmento, f'data-cuenta="{cuenta.pk}:{rol}:{cuenta.username}"')
                self.assertContains(fragmento, 'id="scripts-pagina"')
                self.assertContains(fragmento, 'id="menuLateral"')
                self.assertNotContains(fragmento, '<header class="topbar ')
                self.assertNotContains(fragmento, 'class="pie-institucional"')
                self.assertLess(len(fragmento.content), len(completa.content))
                self.assertIn("X-Hephys-Navegacion", completa.headers["Vary"])
                self.assertIn("X-Hephys-Navegacion", fragmento.headers["Vary"])
                self.assertIn("no-store", fragmento.headers["Cache-Control"])

    def test_navegacion_parcial_respeta_los_permisos(self):
        encabezados = {"X-Hephys-Navegacion": "1"}
        url = reverse(self.PANELES[User.Rol.ADMINISTRADOR])
        self.assertEqual(self.client.get(url, headers=encabezados).status_code, 302)
        self.client.force_login(self.cuentas[User.Rol.ALUMNO])
        self.assertEqual(self.client.get(url, headers=encabezados).status_code, 403)

    def test_cuentas_deshabilitadas_no_inician_sesion(self):
        for rol, cuenta in self.cuentas.items():
            with self.subTest(rol=rol):
                cache.clear()
                cuenta.is_active = False
                cuenta.save(update_fields=["is_active"])
                respuesta = self.client.post(reverse("usuario:login"), {
                    "matricula": self._identificador(rol), "password": self.CLAVE,
                })
                self.assertEqual(respuesta.status_code, 200)
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_revoca_el_acceso_para_todos_los_roles(self):
        for rol, panel in self.PANELES.items():
            with self.subTest(rol=rol):
                self.client.force_login(self.cuentas[rol])
                self.client.post(reverse("usuario:logout"))
                self.assertNotIn("_auth_user_id", self.client.session)
                self.assertEqual(self.client.get(reverse(panel)).status_code, 302)

    def test_login_no_acepta_un_rol_inyectado_en_el_formulario(self):
        respuesta = self.client.post(reverse("usuario:login"), {
            "matricula": self._identificador(User.Rol.ALUMNO), "password": self.CLAVE,
            "rol": User.Rol.ADMINISTRADOR,
        })
        self.assertRedirects(respuesta, reverse(self.PANELES[User.Rol.ALUMNO]))
        cuenta = self.cuentas[User.Rol.ALUMNO]
        cuenta.refresh_from_db()
        self.assertEqual(cuenta.rol, User.Rol.ALUMNO)

    def test_next_externo_no_desvia_el_login_de_ningun_rol(self):
        for rol, panel in self.PANELES.items():
            with self.subTest(rol=rol):
                self.client.logout()
                respuesta = self.client.post(reverse("usuario:login"), {
                    "matricula": self._identificador(rol), "password": self.CLAVE,
                    "next": "https://example.invalid/otro-sitio/",
                })
                self.assertRedirects(respuesta, reverse(panel))
