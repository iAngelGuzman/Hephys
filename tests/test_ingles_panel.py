"""Pruebas del panel de dictamen de Inglés (HEP-10)."""

import hashlib
import secrets
import json
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.files.storage import FileSystemStorage
from django.test import TestCase, override_settings
from django.urls import reverse

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import ComprobanteIngles, Solicitud
from app.models.usuario import User
from tests.test_ingles import pdf_valido

SIN_MANIFEST = {
    "HEPHYS_RESOLUTION_KEY": secrets.token_hex(32),
    "STORAGES": {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
}


class InglesPanelTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._carpeta = tempfile.mkdtemp()
        cls._campos = [
            ComprobanteIngles._meta.get_field("archivo"),
            Solicitud._meta.get_field("documento_resolucion"),
        ]
        cls._storages = [campo.storage for campo in cls._campos]
        for campo in cls._campos:
            campo.storage = FileSystemStorage(location=cls._carpeta)
        cls._override = override_settings(**SIN_MANIFEST)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        for campo, storage in zip(cls._campos, cls._storages):
            campo.storage = storage
        cls._override.disable()
        shutil.rmtree(cls._carpeta, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.secretaria_user = User.objects.create_user(
            "secretaria", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        self.secretaria = Secretaria.objects.create(user=self.secretaria_user)
        self.academica = User.objects.create_user("academica", rol=User.Rol.ADMINISTRADOR)
        self.alumno_user = User.objects.create_user(
            "S24000001", password="x", rol=User.Rol.ALUMNO
        )
        self.estudiante = Estudiante.objects.create(
            user=self.alumno_user,
            nombres="Ana",
            apellido_paterno="Pérez",
            apellido_materno="López",
            matricula="S24000001",
            carrera=Estudiante.ProgramaEducativo.LIS,
            semestre=3,
            secretaria=self.secretaria,
            numero_bajas=0,
        )
        self.otro_user = User.objects.create_user(
            "S24000002", password="x", rol=User.Rol.ALUMNO
        )
        self.otro_estudiante = Estudiante.objects.create(
            user=self.otro_user,
            nombres="Luis",
            apellido_paterno="Gómez",
            apellido_materno="Ruiz",
            matricula="S24000002",
            carrera=Estudiante.ProgramaEducativo.LIS,
            semestre=3,
            secretaria=self.secretaria,
            numero_bajas=0,
        )
        self.otra_secretaria_user = User.objects.create_user(
            "secretaria2", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        Secretaria.objects.create(user=self.otra_secretaria_user)

    def _solicitud(self, estado=Solicitud.Estado.PENDIENTE):
        return Solicitud.objects.create(
            estudiante=self.estudiante,
            tipo_tramite=Solicitud.TipoTramite.INGLES,
            estado=estado,
        )

    def _aprobar(self, solicitud, dictamen="Cumple con el requisito."):
        return self.client.post(
            reverse("administrador:aprobar_solicitud", args=[solicitud.id]),
            data=json.dumps({"dictamen": dictamen}),
            content_type="application/json",
        )

    def test_flujo_completo_desde_la_carga_hasta_la_descarga_de_la_resolucion(self):
        self.client.force_login(self.alumno_user)
        envio = self.client.post(
            reverse("solicitud:solicitar_ingles"),
            {"comprobante": pdf_valido(), "observaciones": "Certificación B2"},
            follow=True,
        )
        self.assertRedirects(envio, reverse("estudiante:mis_solicitudes"))
        self.assertContains(envio, "Solicitud de Acreditación de Inglés enviada correctamente.")
        solicitud = Solicitud.objects.get(
            estudiante=self.estudiante, tipo_tramite=Solicitud.TipoTramite.INGLES
        )
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)

        self.client.force_login(self.academica)
        pendientes = self.client.get(reverse("administrador:solicitudes_pendientes"))
        self.assertIn(solicitud, pendientes.context["solicitudes"])
        comprobante = self.client.get(reverse("estudiante:ver_comprobante_ingles", args=[solicitud.pk]))
        self.assertEqual(comprobante.status_code, 200)
        self.assertEqual(comprobante["Content-Type"], "application/pdf")
        self.assertEqual(self._aprobar(solicitud, "El comprobante acredita el nivel B2.").status_code, 200)

        self.client.force_login(self.alumno_user)
        historial = self.client.get(reverse("estudiante:historial_solicitudes"))
        self.assertEqual(historial.status_code, 200)
        resultado = next(dato for dato in historial.context["solicitudes_json"] if dato["id"] == solicitud.pk)
        self.assertEqual(resultado["estado"], Solicitud.Estado.ACEPTADA)
        self.assertEqual(resultado["dictamen"], "El comprobante acredita el nivel B2.")
        self.assertTrue(resultado["tiene_resolucion"])
        resolucion = self.client.get(reverse("estudiante:ver_resolucion", args=[solicitud.pk]))
        self.assertEqual(resolucion.status_code, 200)
        self.assertTrue(resolucion.content.startswith(b"%PDF-"))

    def test_aprobar_registra_dictamen_responsable_y_resolucion(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)

        respuesta = self._aprobar(solicitud, "Acreditación válida.")

        self.assertEqual(respuesta.status_code, 200)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.ACEPTADA)
        self.assertEqual(solicitud.revisor, self.academica)
        self.assertIsNotNone(solicitud.fecha_dictamen)
        self.assertEqual(solicitud.dictamen, "Acreditación válida.")
        self.assertTrue(solicitud.documento_resolucion)
        self.assertTrue(solicitud.documento_resolucion.name.endswith(".pdf.enc"))
        self.assertTrue(
            Path(solicitud.documento_resolucion.path).is_file()
        )
        self.assertEqual(
            solicitud.bitacora.first().comentarios, "Acreditación válida."
        )
        self.assertEqual(
            solicitud.bitacora.first().usuario_responsable, self.academica
        )
        historial = self.client.get(reverse("administrador:historial_solicitudes"))
        self.assertEqual(historial.status_code, 200)
        self.assertIn(solicitud, historial.context["historial"])
        self.assertContains(historial, "La solicitud se aprobó correctamente.")
        self.assertNotContains(
            self.client.get(reverse("administrador:historial_solicitudes")),
            "La solicitud se aprobó correctamente.",
        )

    def test_rechazar_registra_motivo_responsable_y_fecha(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)

        respuesta = self.client.post(
            reverse("administrador:rechazar_solicitud", args=[solicitud.id]),
            data=json.dumps({"motivo": "Comprobante ilegible."}),
            content_type="application/json",
        )

        self.assertEqual(respuesta.status_code, 200)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.RECHAZADA_ACADEMICA)
        self.assertEqual(solicitud.motivo_rechazo, "Comprobante ilegible.")
        self.assertEqual(solicitud.dictamen, "Comprobante ilegible.")
        self.assertEqual(solicitud.revisor, self.academica)
        self.assertIsNotNone(solicitud.fecha_dictamen)
        self.assertFalse(solicitud.documento_resolucion)
        self.assertContains(
            self.client.get(reverse("administrador:solicitudes_pendientes")),
            "La solicitud se rechazó correctamente.",
        )

    def test_no_se_puede_dictaminar_dos_veces(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)
        self.assertEqual(self._aprobar(solicitud).status_code, 200)
        self.client.get(reverse("administrador:solicitudes_pendientes"))
        solicitud.refresh_from_db()
        nombre = solicitud.documento_resolucion.name
        movimientos = solicitud.bitacora.count()

        respuesta = self._aprobar(solicitud)

        self.assertEqual(respuesta.status_code, 409)
        self.assertIn("ya fue procesada", respuesta.json()["error"])
        self.assertNotContains(
            self.client.get(reverse("administrador:solicitudes_pendientes")),
            "La solicitud se aprobó correctamente.",
        )
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.documento_resolucion.name, nombre)
        self.assertEqual(solicitud.bitacora.count(), movimientos)
        self.client.force_login(self.alumno_user)
        descarga = self.client.get(
            reverse("estudiante:ver_resolucion", args=[solicitud.id])
        )
        self.assertEqual(descarga.status_code, 200)

    def test_fallo_al_guardar_el_dictamen_retira_el_pdf_y_conserva_el_estado(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)
        carpeta = Path(self._carpeta)
        archivos_previos = set(carpeta.rglob("*.pdf*"))
        with patch.object(Solicitud, "save", side_effect=RuntimeError("Fallo de prueba")):
            with self.assertLogs("app.views.administracion", level="ERROR"):
                respuesta = self._aprobar(solicitud)
        self.assertEqual(respuesta.status_code, 500)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)
        self.assertFalse(solicitud.documento_resolucion)
        self.assertEqual(solicitud.bitacora.count(), 1)
        self.assertEqual(set(carpeta.rglob("*.pdf*")), archivos_previos)

    def test_otra_secretaria_no_puede_dictaminar(self):
        solicitud = self._solicitud()
        self.client.force_login(self.otra_secretaria_user)

        respuesta = self._aprobar(solicitud)

        self.assertEqual(respuesta.status_code, 403)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)

    def test_grupo_asignado_no_resuelve_ingles_por_sus_rutas(self):
        solicitud = self._solicitud()
        self.client.force_login(self.secretaria_user)
        for ruta in ("aprobar_solicitud", "rechazar_solicitud"):
            respuesta = self.client.post(reverse("secretaria:" + ruta, args=[solicitud.pk]),
                                         {"motivo": "Prueba"}, content_type="application/json")
            self.assertEqual(respuesta.status_code, 404)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)

    def test_alumno_no_puede_dictaminar(self):
        solicitud = self._solicitud()
        self.client.force_login(self.alumno_user)

        respuesta = self._aprobar(solicitud)

        self.assertEqual(respuesta.status_code, 403)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)

    def test_dueno_descarga_su_resolucion(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)
        self._aprobar(solicitud)
        solicitud.refresh_from_db()
        contenido = Path(solicitud.documento_resolucion.path).read_bytes()

        self.client.force_login(self.alumno_user)
        respuesta = self.client.get(
            reverse("estudiante:ver_resolucion", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["Content-Type"], "application/pdf")
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")
        self.assertEqual(respuesta["X-Content-Type-Options"], "nosniff")
        self.assertNotIn(b"%PDF-", contenido)
        self.assertTrue(respuesta.content.startswith(b"%PDF-"))
        self.assertEqual(hashlib.sha256(respuesta.content).hexdigest(), solicitud.hash_resolucion)

    def test_otro_alumno_no_descarga_la_resolucion(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)
        self._aprobar(solicitud)

        self.client.force_login(self.otro_user)
        respuesta = self.client.get(
            reverse("estudiante:ver_resolucion", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 404)

    def test_resolucion_alterada_no_se_entrega(self):
        solicitud = self._solicitud()
        self.client.force_login(self.academica)
        self._aprobar(solicitud)
        solicitud.refresh_from_db()

        with open(solicitud.documento_resolucion.path, "ab") as archivo:
            archivo.write(b"alterado")

        self.client.force_login(self.alumno_user)
        respuesta = self.client.get(
            reverse("estudiante:ver_resolucion", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 404)
