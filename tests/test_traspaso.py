"""Pruebas de Equivalencia/Revalidación de EE (HEP-11, HEP-12 y HEP-15)."""

import hashlib
import json
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path

from django.core.files.storage import FileSystemStorage
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse

from app.controllers.excepciones_solicitud import TramiteNoPermitidoError
from app.controllers.servicios_traspaso import crear_traspaso
from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import BitacoraTransaccional, Solicitud
from app.models.traspaso import DetalleTraspaso, EstadoEquivalencia, Traspaso
from app.models.usuario import User

SIN_MANIFEST = {
    "STORAGES": {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
}


class TraspasoBase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._carpeta = tempfile.mkdtemp()
        cls._campo_resolucion = Solicitud._meta.get_field(
            "documento_resolucion"
        )
        cls._storage_original = cls._campo_resolucion.storage
        cls._campo_resolucion.storage = FileSystemStorage(
            location=cls._carpeta
        )
        cls._override = override_settings(**SIN_MANIFEST)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._campo_resolucion.storage = cls._storage_original
        cls._override.disable()
        shutil.rmtree(cls._carpeta, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.secretaria_user = User.objects.create_user(
            "secretaria", password="x", rol=User.Rol.SECRETARIA_GRUPO
        )
        self.secretaria = Secretaria.objects.create(user=self.secretaria_user)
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
        self.coordinador = User.objects.create_user(
            "coordinador", password="x", rol=User.Rol.COORDINADOR
        )
        self.admin = User.objects.create_user(
            "admin", password="x", rol=User.Rol.ADMINISTRADOR
        )

    def _datos(self, institucion="Universidad de Origen"):
        return {
            "institucion_origen": institucion,
            "carrera_origen": "Ingeniería de Software",
            "promedio_origen": Decimal("88.50"),
            "semestre_origen": 4,
            "observaciones": "",
        }

    def _detalles(self):
        return [
            {
                "materia_origen": "Programación I",
                "clave_origen": "PROG1",
                "creditos_origen": 8,
                "calificacion_origen": Decimal("90.00"),
                "materia_destino_nombre": "",
                "observaciones": "",
            },
            {
                "materia_origen": "Bases de Datos",
                "clave_origen": "BD1",
                "creditos_origen": 8,
                "calificacion_origen": Decimal("85.00"),
                "materia_destino_nombre": "",
                "observaciones": "",
            },
        ]

    def _crear(self, estudiante=None, detalles=None):
        return crear_traspaso(
            estudiante or self.estudiante,
            self._datos(),
            detalles or self._detalles(),
        )

    def _traspaso_pendiente(self):
        solicitud = self._crear()
        solicitud.estado = Solicitud.Estado.PENDIENTE
        solicitud.save(update_fields=["estado"])
        return solicitud


class TraspasoModeloTests(TraspasoBase):
    def test_alta_valida_crea_solicitud_expediente_y_detalles(self):
        solicitud = self._crear()

        self.assertEqual(
            solicitud.tipo_tramite, Solicitud.TipoTramite.TRASPASO
        )
        self.assertEqual(
            solicitud.estado, Solicitud.Estado.PENDIENTE_ACADEMICA
        )
        self.assertTrue(Traspaso.objects.filter(solicitud=solicitud).exists())
        self.assertEqual(solicitud.traspaso.detalles.count(), 2)
        self.assertEqual(
            solicitud.bitacora.filter(estatus_nuevo="Solicitado").count(), 1
        )

    def test_no_permite_segundo_traspaso_activo(self):
        self._crear()

        with self.assertRaises(TramiteNoPermitidoError):
            self._crear()

        self.assertEqual(
            Solicitud.objects.filter(
                estudiante=self.estudiante,
                tipo_tramite=Solicitud.TipoTramite.TRASPASO,
            ).count(),
            1,
        )

    def test_fallo_en_detalle_revierte_todo(self):
        detalles = self._detalles()
        detalles.append(dict(detalles[0]))  # materia repetida

        with self.assertRaises(IntegrityError):
            self._crear(detalles=detalles)

        self.assertFalse(
            Solicitud.objects.filter(
                tipo_tramite=Solicitud.TipoTramite.TRASPASO
            ).exists()
        )
        self.assertFalse(Traspaso.objects.exists())
        self.assertFalse(DetalleTraspaso.objects.exists())

    def test_restriccion_de_calificacion_en_base_de_datos(self):
        detalles = self._detalles()
        detalles[0]["calificacion_origen"] = Decimal("101")

        with self.assertRaises(IntegrityError):
            self._crear(detalles=detalles)

        self.assertFalse(
            Solicitud.objects.filter(
                tipo_tramite=Solicitud.TipoTramite.TRASPASO
            ).exists()
        )

    def test_mysql_rechaza_una_materia_sin_expediente_existente(self):
        solicitud = self._crear()
        expediente = solicitud.traspaso
        id_ausente = expediente.pk + 1
        self.assertFalse(Traspaso.objects.filter(pk=id_ausente).exists())

        with self.assertRaises(IntegrityError), transaction.atomic():
            DetalleTraspaso.objects.create(
                traspaso_id=id_ausente,
                materia_origen="Materia de prueba",
                creditos_origen=4,
                calificacion_origen=Decimal("90.00"),
            )

        self.assertEqual(expediente.detalles.count(), 2)
        self.assertFalse(DetalleTraspaso.objects.filter(traspaso_id=id_ausente).exists())

    def test_bitacora_es_solo_anexar_en_la_aplicacion(self):
        self._crear()
        movimiento = BitacoraTransaccional.objects.first()

        movimiento.comentarios = "alterado"
        with self.assertRaises(ValueError):
            movimiento.save()

        with self.assertRaises(ValueError):
            movimiento.delete()


class TraspasoCoordinacionTests(TraspasoBase):
    def test_estilo_institucional_al_abrir_ambas_pantallas_de_traspaso(self):
        solicitud = self._crear()
        destinos = (
            (self.alumno_user, reverse("solicitud:solicitar_traspaso")),
            (self.coordinador, reverse("coordinacion:detalle_traspaso", args=[solicitud.pk])),
        )
        for cuenta, url in destinos:
            self.client.force_login(cuenta)
            for encabezados in ({}, {"X-Hephys-Navegacion": "1"}):
                with self.subTest(url=url, encabezados=encabezados):
                    respuesta = self.client.get(url, headers=encabezados)
                    self.assertContains(respuesta, "solicitud/css/traspaso.css")
                    self.assertNotContains(respuesta, "<style>")

    def test_coordinador_aprueba_y_turna_a_secretaria(self):
        solicitud = self._crear()
        detalle = solicitud.traspaso.detalles.first()
        self.client.force_login(self.coordinador)

        respuesta = self.client.post(
            reverse(
                "coordinacion:aprobar_traspaso", args=[solicitud.id]
            ),
            {
                "dictamen": "Equivalencias procedentes.",
                f"estado_{detalle.id}": EstadoEquivalencia.EQUIVALENTE,
                f"materia_destino_{detalle.id}": "Programación",
                f"creditos_destino_{detalle.id}": "8",
            },
        )

        self.assertRedirects(
            respuesta, reverse("coordinacion:dashboard"), fetch_redirect_response=False
        )
        self.assertContains(
            self.client.get(reverse("coordinacion:dashboard")),
            "turnado a Secretaría Académica",
        )
        solicitud.refresh_from_db()
        detalle.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)
        self.assertEqual(solicitud.revisor, self.coordinador)
        self.assertEqual(solicitud.dictamen, "Equivalencias procedentes.")
        self.assertEqual(
            detalle.estado_equivalencia, EstadoEquivalencia.EQUIVALENTE
        )
        self.assertEqual(detalle.materia_destino_nombre, "Programación")
        self.assertEqual(detalle.creditos_destino, 8)
        self.assertEqual(
            solicitud.bitacora.first().comentarios,
            "Equivalencias procedentes.",
        )

    def test_coordinador_rechaza_con_motivo(self):
        solicitud = self._crear()
        self.client.force_login(self.coordinador)

        respuesta = self.client.post(
            reverse(
                "coordinacion:rechazar_traspaso", args=[solicitud.id]
            ),
            {"motivo": "La institución no está reconocida."},
        )

        self.assertRedirects(respuesta, reverse("coordinacion:dashboard"))
        solicitud.refresh_from_db()
        self.assertEqual(
            solicitud.estado, Solicitud.Estado.RECHAZADA_ACADEMICA
        )
        self.assertEqual(
            solicitud.motivo_rechazo, "La institución no está reconocida."
        )
        self.assertEqual(solicitud.revisor, self.coordinador)

    def test_transicion_invalida_no_cambia_el_estado(self):
        solicitud = self._traspaso_pendiente()
        self.client.force_login(self.coordinador)

        respuesta = self.client.post(
            reverse(
                "coordinacion:aprobar_traspaso", args=[solicitud.id]
            ),
            {"dictamen": "Intento fuera de orden."},
        )

        self.assertRedirects(
            respuesta,
            reverse(
                "coordinacion:detalle_traspaso", args=[solicitud.id]
            ),
        )
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.PENDIENTE)

    def test_alumno_y_secretaria_no_entran_al_panel_de_coordinacion(self):
        for usuario in (self.alumno_user, self.secretaria_user):
            self.client.force_login(usuario)
            self.assertEqual(
                self.client.get(reverse("coordinacion:dashboard")).status_code,
                403,
            )

    def test_coordinador_no_abre_expedientes_que_no_son_traspaso(self):
        otra = Solicitud.objects.create(
            estudiante=self.estudiante,
            tipo_tramite=Solicitud.TipoTramite.ALTA,
            estado=Solicitud.Estado.PENDIENTE_ACADEMICA,
        )
        self.client.force_login(self.coordinador)

        respuesta = self.client.get(
            reverse(
                "coordinacion:detalle_traspaso", args=[otra.id]
            )
        )

        self.assertEqual(respuesta.status_code, 404)


class TraspasoAcademicaTests(TraspasoBase):
    def _aprobar_admin(self, solicitud, dictamen="Traspaso autorizado."):
        return self.client.post(
            reverse("administrador:aprobar_solicitud", args=[solicitud.id]),
            data=json.dumps({"dictamen": dictamen}),
            content_type="application/json",
        )

    def test_secretaria_academica_aprueba_y_emite_resolucion(self):
        solicitud = self._traspaso_pendiente()
        self.client.force_login(self.admin)

        respuesta = self._aprobar_admin(solicitud)

        self.assertEqual(respuesta.status_code, 200)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.ACEPTADA)
        self.assertEqual(solicitud.revisor, self.admin)
        self.assertEqual(solicitud.dictamen, "Traspaso autorizado.")
        self.assertTrue(solicitud.documento_resolucion)
        self.assertEqual(
            solicitud.hash_resolucion,
            hashlib.sha256(
                Path(solicitud.documento_resolucion.path).read_bytes()
            ).hexdigest(),
        )
        self.assertEqual(solicitud.traspaso.dictamen, "Traspaso autorizado.")
        self.assertEqual(self._aprobar_admin(solicitud).status_code, 409)
        descarga = self.client.get(
            reverse("estudiante:ver_resolucion", args=[solicitud.id])
        )
        self.assertEqual(descarga.status_code, 200)

    def test_secretaria_academica_rechaza(self):
        solicitud = self._traspaso_pendiente()
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("administrador:rechazar_solicitud", args=[solicitud.id]),
            data=json.dumps({"motivo": "Faltan programas de estudio."}),
            content_type="application/json",
        )

        self.assertEqual(respuesta.status_code, 200)
        solicitud.refresh_from_db()
        self.assertEqual(
            solicitud.estado, Solicitud.Estado.RECHAZADA_ACADEMICA
        )
        self.assertEqual(
            solicitud.motivo_rechazo, "Faltan programas de estudio."
        )

    def test_no_se_puede_aprobar_antes_de_coordinacion(self):
        solicitud = self._crear()
        self.client.force_login(self.admin)

        respuesta = self._aprobar_admin(solicitud)

        self.assertEqual(respuesta.status_code, 409)
        solicitud.refresh_from_db()
        self.assertEqual(
            solicitud.estado, Solicitud.Estado.PENDIENTE_ACADEMICA
        )

    def test_resolucion_solo_para_quien_puede_ver_el_expediente(self):
        solicitud = self._traspaso_pendiente()
        secretaria_otro_grupo = User.objects.create_user(
            "secretaria_otro_grupo", rol=User.Rol.SECRETARIA_GRUPO
        )
        otro_grupo = Secretaria.objects.create(user=secretaria_otro_grupo)
        self.otro_estudiante.secretaria = otro_grupo
        self.otro_estudiante.save(update_fields=["secretaria"])
        self.client.force_login(self.admin)
        self.assertEqual(self._aprobar_admin(solicitud).status_code, 200)
        url = reverse("estudiante:ver_resolucion", args=[solicitud.id])
        casos = (
            (self.alumno_user, 200),
            (self.secretaria_user, 200),
            (self.coordinador, 200),
            (self.otro_user, 404),
            (secretaria_otro_grupo, 404),
        )
        for usuario, estado_esperado in casos:
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                self.assertEqual(self.client.get(url).status_code, estado_esperado)

    def test_resolucion_alterada_no_se_entrega(self):
        solicitud = self._traspaso_pendiente()
        self.client.force_login(self.admin)
        self._aprobar_admin(solicitud)
        solicitud.refresh_from_db()

        with open(solicitud.documento_resolucion.path, "ab") as archivo:
            archivo.write(b"alterado")

        self.client.force_login(self.alumno_user)
        self.assertEqual(
            self.client.get(
                reverse("estudiante:ver_resolucion", args=[solicitud.id])
            ).status_code,
            404,
        )
