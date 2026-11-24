"""Pruebas de acceso por rol y de propiedad de solicitudes (HEP-08)."""

from django.test import TestCase
from django.urls import reverse

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import (
    ComprobantePago,
    ExperienciaEducativa,
    ExperienciaEducativaOferta,
    Solicitud,
)
from app.models.usuario import User


class BaseRoles(TestCase):
    def setUp(self):
        self.usuario_secretaria = User.objects.create_user(
            "secretaria", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        self.secretaria = Secretaria.objects.create(user=self.usuario_secretaria)

        self.usuario_admin = User.objects.create_user(
            "admin", password="x", rol=User.Rol.ADMINISTRADOR
        )

        self.usuario_alumno = User.objects.create_user(
            "S24000001", password="x", rol=User.Rol.ALUMNO
        )
        self.estudiante = Estudiante.objects.create(
            user=self.usuario_alumno,
            nombres="Ana",
            apellido_paterno="Pérez",
            apellido_materno="López",
            matricula="S24000001",
            carrera=Estudiante.ProgramaEducativo.LIS,
            semestre=3,
            secretaria=self.secretaria,
            numero_bajas=0,
        )

        self.usuario_otro = User.objects.create_user(
            "S24000002", password="x", rol=User.Rol.ALUMNO
        )
        self.otro_estudiante = Estudiante.objects.create(
            user=self.usuario_otro,
            nombres="Luis",
            apellido_paterno="Gómez",
            apellido_materno="Ruiz",
            matricula="S24000002",
            carrera=Estudiante.ProgramaEducativo.LIS,
            semestre=3,
            secretaria=self.secretaria,
            numero_bajas=0,
        )

        self.solicitud = Solicitud.objects.create(
            estudiante=self.estudiante,
            tipo_tramite=Solicitud.TipoTramite.CONSTANCIA,
        )
        self.solicitud_otro = Solicitud.objects.create(
            estudiante=self.otro_estudiante,
            tipo_tramite=Solicitud.TipoTramite.CONSTANCIA,
        )


class AccesoPorRolTests(BaseRoles):
    def test_alumno_no_entra_al_panel_administrativo(self):
        self.client.force_login(self.usuario_alumno)
        self.assertEqual(
            self.client.get(reverse("administrador:dashboard")).status_code, 403
        )

    def test_alumno_no_entra_al_panel_de_secretaria(self):
        self.client.force_login(self.usuario_alumno)
        self.assertEqual(
            self.client.get(reverse("secretaria:dashboard")).status_code, 403
        )

    def test_secretaria_no_entra_al_panel_administrativo(self):
        self.client.force_login(self.usuario_secretaria)
        self.assertEqual(
            self.client.get(reverse("administrador:dashboard")).status_code, 403
        )

    def test_sin_sesion_redirige_al_login(self):
        respuesta = self.client.get(reverse("administrador:dashboard"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("usuario:login"), respuesta["Location"])

    def test_cerrar_sesion_revoca_el_acceso(self):
        self.client.force_login(self.usuario_admin)
        self.client.post(reverse("usuario:logout"))
        respuesta = self.client.get(reverse("administrador:dashboard"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("usuario:login"), respuesta["Location"])


class PropiedadDeSolicitudesTests(BaseRoles):
    def test_alumno_no_abre_el_documento_medico_de_otro(self):
        self.client.force_login(self.usuario_alumno)
        respuesta = self.client.get(
            reverse(
                "estudiante:ver_documento_medico",
                args=[self.solicitud_otro.id],
            )
        )
        self.assertEqual(respuesta.status_code, 404)

    def test_alumno_no_abre_el_comprobante_de_otro(self):
        comprobante = ComprobantePago.objects.create(
            solicitud=self.solicitud_otro,
            folio="1234567",
            archivo="papeleta.pdf",
        )
        self.client.force_login(self.usuario_alumno)
        respuesta = self.client.get(
            reverse("estudiante:ver_comprobante_pdf"),
            {"id": comprobante.id},
        )
        self.assertEqual(respuesta.status_code, 404)


class AlcanceSecretariaTests(BaseRoles):
    def setUp(self):
        super().setUp()
        usuario_otra_secretaria = User.objects.create_user(
            "secretaria2", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        self.otra_secretaria = Secretaria.objects.create(user=usuario_otra_secretaria)

        usuario_ajeno = User.objects.create_user(
            "S24000003", password="x", rol=User.Rol.ALUMNO
        )
        estudiante_ajeno = Estudiante.objects.create(
            user=usuario_ajeno,
            nombres="Marta",
            apellido_paterno="Sánchez",
            apellido_materno="Díaz",
            matricula="S24000003",
            carrera=Estudiante.ProgramaEducativo.LIS,
            semestre=3,
            secretaria=self.otra_secretaria,
            numero_bajas=0,
        )
        self.solicitud_ajena = Solicitud.objects.create(
            estudiante=estudiante_ajeno,
            tipo_tramite=Solicitud.TipoTramite.CONSTANCIA,
        )

    def test_dashboard_solo_muestra_solicitudes_de_sus_alumnos(self):
        self.client.force_login(self.usuario_secretaria)
        respuesta = self.client.get(reverse("secretaria:dashboard"))
        self.assertEqual(respuesta.status_code, 200)
        ids = [solicitud.id for solicitud in respuesta.context["solicitudes"]]
        self.assertIn(self.solicitud.id, ids)
        self.assertNotIn(self.solicitud_ajena.id, ids)

    def test_no_puede_aprobar_solicitud_de_otra_secretaria(self):
        self.client.force_login(self.usuario_secretaria)
        respuesta = self.client.post(
            reverse(
                "secretaria:aprobar_solicitud",
                args=[self.solicitud_ajena.id],
            )
        )
        self.assertEqual(respuesta.status_code, 404)
        self.solicitud_ajena.refresh_from_db()
        self.assertEqual(self.solicitud_ajena.estado, Solicitud.Estado.PENDIENTE)


class RollbackAprobacionTests(BaseRoles):
    def test_si_un_nrc_no_tiene_cupo_no_se_descuenta_el_anterior(self):
        experiencia = ExperienciaEducativa.objects.create(
            nombre="Cálculo Diferencial", creditos=6
        )
        oferta_con_cupo = ExperienciaEducativaOferta.objects.create(
            experiencia_educativa=experiencia,
            nrc="10001",
            horarios=[],
            cupo=5,
        )
        ExperienciaEducativaOferta.objects.create(
            experiencia_educativa=experiencia,
            nrc="10002",
            horarios=[],
            cupo=0,
        )
        solicitud = Solicitud.objects.create(
            estudiante=self.estudiante,
            tipo_tramite=Solicitud.TipoTramite.ALTA,
            materia_nrc="10001,10002",
        )

        self.client.force_login(self.usuario_secretaria)
        respuesta = self.client.post(
            reverse("secretaria:aprobar_solicitud", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 400)
        oferta_con_cupo.refresh_from_db()
        solicitud.refresh_from_db()
        self.assertEqual(oferta_con_cupo.cupo, 5)
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)
