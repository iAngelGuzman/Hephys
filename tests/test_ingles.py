"""Pruebas del módulo de Acreditación de Inglés (HEP-09)."""

import hashlib
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import BitacoraTransaccional, ComprobanteIngles, Solicitud
from app.models.usuario import User
from app.views.forms.solicitud import SolicitudInglesForm

SIN_MANIFEST = {
    "STORAGES": {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
}


def contenido_pdf(*, con_paginas=True):
    """PDF de prueba con catálogo, página, contenido y tabla xref reales."""
    contenido = b"q 1 0 0 1 0 0 cm Q\n"
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        (b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>" if con_paginas
         else b"<< /Type /Pages /Kids [] /Count 0 >>"),
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(contenido)).encode() + b" >>\nstream\n"
        + contenido + b"endstream",
    ]
    if not con_paginas:
        objetos = objetos[:2]
    resultado = b"%PDF-1.4\n"
    offsets = [0]
    for numero, objeto in enumerate(objetos, 1):
        offsets.append(len(resultado))
        resultado += str(numero).encode() + b" 0 obj\n" + objeto + b"\nendobj\n"
    xref = len(resultado)
    cantidad = str(len(objetos) + 1).encode()
    resultado += b"xref\n0 " + cantidad + b"\n0000000000 65535 f \n"
    for offset in offsets[1:]:
        resultado += f"{offset:010d} 00000 n \n".encode()
    return resultado + (
        b"trailer\n<< /Size " + cantidad + b" /Root 1 0 R >>\nstartxref\n"
        + str(xref).encode() + b"\n%%EOF\n"
    )


def pdf_valido(nombre="certificado.pdf", relleno=b""):
    return SimpleUploadedFile(
        nombre,
        contenido_pdf() + relleno,
        content_type="application/pdf",
    )


class ComprobanteInglesFormTests(SimpleTestCase):
    def test_cabecera_pdf_sin_estructura_no_es_un_comprobante_valido(self):
        form = SolicitudInglesForm(files={"comprobante": SimpleUploadedFile(
            "certificado.pdf", b"%PDF-1.4\ncontenido falso\n%%EOF"
        )})
        self.assertFalse(form.is_valid())
        self.assertIn("no es un PDF válido", form.errors["comprobante"][0])

    def test_pdf_sin_paginas_se_rechaza(self):
        form = SolicitudInglesForm(files={"comprobante": SimpleUploadedFile(
            "certificado.pdf", contenido_pdf(con_paginas=False)
        )})
        self.assertFalse(form.is_valid())

    def test_pdf_truncado_se_rechaza(self):
        form = SolicitudInglesForm(files={"comprobante": SimpleUploadedFile(
            "certificado.pdf", contenido_pdf().split(b"startxref")[0]
        )})
        self.assertFalse(form.is_valid())

    def test_pdf_valido_no_depende_del_mime_y_rebobina_el_archivo(self):
        archivo = SimpleUploadedFile(
            "certificado.PDF", contenido_pdf(), content_type="application/octet-stream"
        )
        form = SolicitudInglesForm(files={"comprobante": archivo})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(archivo.tell(), 0)
        self.assertEqual(archivo.read(), contenido_pdf())

    def test_extension_incorrecta_se_rechaza_aunque_el_contenido_sea_pdf(self):
        form = SolicitudInglesForm(files={"comprobante": pdf_valido("certificado.exe")})
        self.assertFalse(form.is_valid())


class InglesTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._carpeta = tempfile.mkdtemp()
        cls._campo_archivo = ComprobanteIngles._meta.get_field("archivo")
        cls._storage_original = cls._campo_archivo.storage
        cls._campo_archivo.storage = FileSystemStorage(location=cls._carpeta)
        cls._override = override_settings(**SIN_MANIFEST)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._campo_archivo.storage = cls._storage_original
        cls._override.disable()
        shutil.rmtree(cls._carpeta, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.usuario_secretaria = User.objects.create_user(
            "secretaria", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        self.secretaria = Secretaria.objects.create(user=self.usuario_secretaria)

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

    def _enviar(self, archivo, observaciones=""):
        return self.client.post(
            reverse("solicitud:solicitar_ingles"),
            {"comprobante": archivo, "observaciones": observaciones},
        )

    def test_envio_valido_guarda_uuid_hash_y_solicitud(self):
        contenido = contenido_pdf()
        self.client.force_login(self.usuario_alumno)

        respuesta = self._enviar(
            SimpleUploadedFile(
                "certificado.pdf", contenido, content_type="application/pdf"
            ),
            observaciones="Nivel B2",
        )

        self.assertRedirects(
            respuesta,
            reverse("estudiante:mis_solicitudes"),
            fetch_redirect_response=False,
        )
        self.assertContains(
            self.client.get(reverse("estudiante:mis_solicitudes")),
            "Solicitud de Acreditación de Inglés enviada correctamente.",
        )
        solicitud = Solicitud.objects.get(
            estudiante=self.estudiante,
            tipo_tramite=Solicitud.TipoTramite.INGLES,
        )
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)
        self.assertEqual(solicitud.observaciones, "Nivel B2")

        comprobante = ComprobanteIngles.objects.get(solicitud=solicitud)
        self.assertEqual(
            comprobante.hash_sha256, hashlib.sha256(contenido).hexdigest()
        )
        self.assertEqual(comprobante.tamano_bytes, len(contenido))
        self.assertEqual(comprobante.nombre_original, "certificado.pdf")
        self.assertRegex(comprobante.archivo.name, r"^[0-9a-f]{32}\.pdf$")
        self.assertTrue(Path(comprobante.archivo.path).is_file())
        self.assertTrue(
            Path(comprobante.archivo.path)
            .resolve()
            .is_relative_to(Path(self._carpeta).resolve())
        )

    def test_archivo_que_no_es_pdf_se_rechaza(self):
        self.client.force_login(self.usuario_alumno)
        respuesta = self._enviar(
            SimpleUploadedFile(
                "certificado.pdf",
                b"esto no es un pdf",
                content_type="application/pdf",
            )
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "no es un PDF válido")
        self.assertFalse(
            Solicitud.objects.filter(
                tipo_tramite=Solicitud.TipoTramite.INGLES
            ).exists()
        )

    def test_archivo_mayor_a_cinco_mb_se_rechaza(self):
        self.client.force_login(self.usuario_alumno)
        respuesta = self._enviar(
            pdf_valido(relleno=b"x" * (5 * 1024 * 1024))
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "5 MB")
        self.assertFalse(
            Solicitud.objects.filter(
                tipo_tramite=Solicitud.TipoTramite.INGLES
            ).exists()
        )

    def test_no_permite_dos_solicitudes_en_tramite(self):
        self.client.force_login(self.usuario_alumno)
        self._enviar(pdf_valido())
        respuesta = self._enviar(pdf_valido())

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ya tienes una solicitud")
        self.assertEqual(
            Solicitud.objects.filter(
                estudiante=self.estudiante,
                tipo_tramite=Solicitud.TipoTramite.INGLES,
            ).count(),
            1,
        )

    def test_fallo_al_guardar_revierte_solicitud_y_borra_archivo(self):
        self.client.force_login(self.usuario_alumno)
        antes = set(Path(self._carpeta).iterdir())

        with mock.patch.object(
            ComprobanteIngles,
            "save",
            side_effect=RuntimeError("fallo simulado"),
        ):
            with self.assertRaises(RuntimeError):
                self._enviar(pdf_valido())

        self.assertFalse(
            Solicitud.objects.filter(
                tipo_tramite=Solicitud.TipoTramite.INGLES
            ).exists()
        )
        self.assertEqual(set(Path(self._carpeta).iterdir()), antes)
        self.assertEqual(ComprobanteIngles.objects.count(), 0)
        self.assertEqual(BitacoraTransaccional.objects.count(), 0)

    def test_dueno_descarga_su_comprobante(self):
        contenido = contenido_pdf()
        self.client.force_login(self.usuario_alumno)
        self._enviar(
            SimpleUploadedFile(
                "certificado.pdf", contenido, content_type="application/pdf"
            )
        )
        solicitud = Solicitud.objects.get(
            tipo_tramite=Solicitud.TipoTramite.INGLES
        )

        respuesta = self.client.get(
            reverse("estudiante:ver_comprobante_ingles", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["Content-Type"], "application/pdf")
        self.assertEqual(respuesta.content, contenido)
        self.assertEqual(respuesta["Cache-Control"], "private, no-store")
        self.assertEqual(respuesta["X-Content-Type-Options"], "nosniff")

    def test_otro_alumno_no_descarga_el_comprobante(self):
        self.client.force_login(self.usuario_alumno)
        self._enviar(pdf_valido())
        solicitud = Solicitud.objects.get(
            tipo_tramite=Solicitud.TipoTramite.INGLES
        )

        self.client.logout()
        self.client.force_login(self.usuario_otro)
        respuesta = self.client.get(
            reverse("estudiante:ver_comprobante_ingles", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 404)

    def test_sin_comprobante_no_crea_solicitud_ni_archivo(self):
        self.client.force_login(self.usuario_alumno)
        antes = set(Path(self._carpeta).iterdir())
        respuesta = self.client.post(reverse("solicitud:solicitar_ingles"), {})
        self.assertContains(respuesta, "Debes adjuntar tu comprobante")
        self.assertFalse(Solicitud.objects.filter(tipo_tramite="ingles").exists())
        self.assertEqual(set(Path(self._carpeta).iterdir()), antes)

    def test_formulario_y_carga_requieren_sesion_y_rol_alumno(self):
        url = reverse("solicitud:solicitar_ingles")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.post(url, {}).status_code, 302)
        self.client.force_login(self.usuario_secretaria)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {"comprobante": pdf_valido()}).status_code, 403)

    def test_post_sin_csrf_se_rechaza_y_con_token_se_registra(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario_alumno)
        url = reverse("solicitud:solicitar_ingles")
        self.assertEqual(cliente.post(url, {"comprobante": pdf_valido()}).status_code, 403)
        self.assertEqual(cliente.get(url).status_code, 200)
        respuesta = cliente.post(url, {
            "comprobante": pdf_valido(),
            "csrfmiddlewaretoken": cliente.cookies["csrftoken"].value,
        })
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(ComprobanteIngles.objects.count(), 1)

    def test_secretaria_ajena_no_descarga_y_secretaria_asignada_si(self):
        self.client.force_login(self.usuario_alumno)
        self._enviar(pdf_valido())
        solicitud = Solicitud.objects.get(tipo_tramite="ingles")
        url = reverse("estudiante:ver_comprobante_ingles", args=[solicitud.id])
        ajena = User.objects.create_user("secretaria_ajena", password="x", rol=User.Rol.SECRETARIA_GRUPO)
        Secretaria.objects.create(user=ajena)
        self.client.force_login(ajena)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.usuario_secretaria)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_fallo_del_almacenamiento_no_deja_solicitud(self):
        self.client.force_login(self.usuario_alumno)
        with mock.patch.object(self._campo_archivo.storage, "save", side_effect=OSError("sin espacio")):
            with self.assertRaises(OSError):
                self._enviar(pdf_valido())
        self.assertFalse(Solicitud.objects.filter(tipo_tramite="ingles").exists())
        self.assertFalse(ComprobanteIngles.objects.exists())

    def test_hash_alterado_no_se_entrega(self):
        self.client.force_login(self.usuario_alumno)
        self._enviar(pdf_valido())
        solicitud = Solicitud.objects.get(
            tipo_tramite=Solicitud.TipoTramite.INGLES
        )
        comprobante = solicitud.comprobante_ingles

        with open(comprobante.archivo.path, "ab") as archivo:
            archivo.write(b"alterado")

        respuesta = self.client.get(
            reverse("estudiante:ver_comprobante_ingles", args=[solicitud.id])
        )

        self.assertEqual(respuesta.status_code, 404)
