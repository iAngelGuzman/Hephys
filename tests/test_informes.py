from datetime import datetime, time, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import BitacoraTransaccional, Solicitud
from app.models.usuario import User


class ResultadosEstudiantesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.academica = User.objects.create_user("academica", rol=User.Rol.ADMINISTRADOR)
        cls.coordinacion = User.objects.create_user("coordinacion", rol=User.Rol.COORDINADOR)
        cls.secretaria = User.objects.create_user("secretaria", rol=User.Rol.SECRETARIA_GRUPO)
        grupo = Secretaria.objects.create(user=cls.secretaria)
        cls.estudiante = cls.crear_estudiante(grupo, "ALUMNO-01")
        cls.otro = cls.crear_estudiante(grupo, "ALUMNO-02")

    @staticmethod
    def crear_estudiante(grupo, matricula):
        return Estudiante.objects.create(
            user=User.objects.create_user(matricula, rol=User.Rol.ALUMNO),
            nombres="Estudiante de prueba",
            matricula=matricula,
            carrera=Estudiante.ProgramaEducativo.LIS,
            secretaria=grupo,
        )

    def setUp(self):
        self.url = reverse("administrador:resultados_estudiantes")
        self.corte = timezone.localdate() - timedelta(days=1)
        self.desde = self.corte - timedelta(days=6)
        self.filtros = {"desde": self.desde.isoformat(), "corte": self.corte.isoformat()}

    def registrar(self, estudiante, tramite, dia, estado=Solicitud.Estado.PENDIENTE):
        solicitud = Solicitud.objects.create(estudiante=estudiante, tipo_tramite=tramite, estado=estado)
        fecha = timezone.make_aware(datetime.combine(dia, time(hour=12)))
        Solicitud.objects.filter(pk=solicitud.pk).update(fecha_solicitud=fecha)
        BitacoraTransaccional.objects.filter(solicitud=solicitud).update(fecha_movimiento=fecha)
        return solicitud

    def test_concilia_estudiantes_solicitudes_y_estado_historico(self):
        ingles = self.registrar(self.estudiante, Solicitud.TipoTramite.INGLES, self.desde)
        self.registrar(self.estudiante, Solicitud.TipoTramite.TRASPASO, self.corte)
        sin_movimiento = self.registrar(self.otro, Solicitud.TipoTramite.INGLES, self.corte)
        BitacoraTransaccional.objects.filter(solicitud=sin_movimiento).update(
            fecha_movimiento=timezone.now()
        )
        self.registrar(self.otro, Solicitud.TipoTramite.CONSTANCIA, self.corte)
        self.registrar(self.otro, Solicitud.TipoTramite.INGLES, self.desde - timedelta(days=1))
        self.registrar(self.otro, Solicitud.TipoTramite.INGLES, self.corte + timedelta(days=1))
        ingles.estado = Solicitud.Estado.ACEPTADA
        ingles.save(update_fields=["estado"])
        self.client.force_login(self.academica)

        respuesta = self.client.get(self.url, self.filtros)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("no-store", respuesta.headers["Cache-Control"])
        self.assertEqual(respuesta.context["total_estudiantes"], 2)
        self.assertEqual(respuesta.context["total_solicitudes"], 3)
        self.assertEqual(
            {fila["estatus_corte"]: fila["total"] for fila in respuesta.context["resumen"]},
            {"En Revisión": 2, "Sin registro al corte": 1},
        )
        self.assertContains(respuesta, "Equivalencia/Revalidación de EE")
        self.assertNotContains(respuesta, "Constancia de Estudios")

    def test_sin_solicitudes_y_periodo_invalido(self):
        self.client.force_login(self.academica)
        respuesta = self.client.get(self.url, self.filtros)
        self.assertContains(respuesta, "No hay solicitudes de estos trámites en el periodo.")
        self.assertEqual(respuesta.context["total_solicitudes"], 0)
        self.assertEqual(respuesta.context["total_estudiantes"], 0)

        respuesta = self.client.get(self.url, {"desde": self.filtros["corte"], "corte": self.filtros["desde"]})
        self.assertFormError(
            respuesta.context["periodo"], "corte",
            "La fecha de corte debe ser igual o posterior a la fecha inicial.",
        )
        self.assertIsNone(respuesta.context.get("pagina"))

    def test_acceso_exclusivo_para_secretaria_academica(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        for usuario in (self.coordinacion, self.secretaria, self.estudiante.user):
            with self.subTest(rol=usuario.rol):
                self.client.force_login(usuario)
                self.assertEqual(self.client.get(self.url, self.filtros).status_code, 403)
