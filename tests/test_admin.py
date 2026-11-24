"""El administrador respeta el modelo de autorización por roles de Hephys."""
from django.contrib import admin
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from app.models.usuario import User


class AdministradorSinGruposTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.superusuario = User.objects.create_superuser(
            username="admin_prueba", email="admin@example.invalid", password="ClaveDePrueba!"
        )

    def setUp(self):
        self.client.force_login(self.superusuario)

    def test_inicio_no_ofrece_grupos_eliminados(self):
        self.assertFalse(admin.site.is_registered(Group))
        respuesta = self.client.get(reverse("admin:index"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, 'href="/admin/auth/group/')
        self.assertContains(respuesta, reverse("admin:app_user_changelist"))

    def test_url_anterior_de_grupos_responde_404(self):
        respuesta = self.client.get("/admin/auth/group/")
        self.assertEqual(respuesta.status_code, 404)

    def test_listado_y_edicion_de_usuarios_funcionan_sin_grupos(self):
        listado = self.client.get(reverse("admin:app_user_changelist"))
        edicion = self.client.get(reverse("admin:app_user_change", args=[self.superusuario.pk]))
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(edicion.status_code, 200)
        self.assertContains(edicion, 'name="rol"')
        self.assertNotContains(edicion, 'name="groups"')
