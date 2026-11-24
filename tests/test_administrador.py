"""Pruebas del panel de la Secretaría Académica (paso 3 de la auditoría)."""

import json
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import (
    CalendarioMatricula,
    ExperienciaEducativa,
    ExperienciaEducativaOferta,
    PeriodoTramite,
    Solicitud,
)
from app.models.usuario import User

SIN_MANIFEST = {
    "STORAGES": {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
}


def pdf_falso(nombre="oferta.pdf"):
    return SimpleUploadedFile(nombre, b"esto no es un pdf", content_type="application/pdf")


@override_settings(**SIN_MANIFEST)
class AdministradorTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", password="x", rol=User.Rol.ADMINISTRADOR)
        self.client.force_login(self.admin)

    def test_titulos_coinciden_con_la_ruta_superior(self):
        paginas = (
            ("administrador:dashboard", "Configuración académica", "h1"),
            ("administrador:configurar_examenes", "Horarios de exámenes", "h1"),
            ("administrador:gestion_cupos", "Gestión de cupos", "h2"),
        )
        for vista, titulo, etiqueta in paginas:
            with self.subTest(vista=vista):
                respuesta = self.client.get(reverse(vista))
                self.assertContains(respuesta, f"<title>{titulo} · Hephys</title>", html=True)
                self.assertContains(respuesta, f"<{etiqueta}>{titulo}</{etiqueta}>", html=True)
                self.assertContains(respuesta, f'<span aria-current="page">{titulo}</span>', html=True)

    def test_control_de_usuarios_lista_y_filtra_todos_los_roles(self):
        nombres = {
            User.Rol.ALUMNO: "alumno_prueba",
            User.Rol.SECRETARIA_GRUPO: "grupo_prueba",
            User.Rol.COORDINADOR: "coord_prueba",
        }
        for rol, nombre in nombres.items():
            User.objects.create_user(nombre, rol=rol)

        url = reverse("administrador:control_usuarios")
        respuesta = self.client.get(url)
        self.assertEqual(
            {usuario.rol for usuario in respuesta.context["usuarios"]},
            set(User.Rol.values),
        )
        self.assertContains(respuesta, "data-editar-usuario", count=4)
        self.assertContains(respuesta, "data-cambiar-estado", count=3)
        self.assertContains(respuesta, 'id="formUsuario"', count=1)
        self.assertContains(respuesta, 'name="password"', count=1)
        url_editar = reverse("administrador:editar_usuario", args=[self.admin.pk])
        self.assertContains(respuesta, f'data-url-editar="{url_editar}"', count=1)

        respuesta = self.client.get(url, {"rol": User.Rol.COORDINADOR, "q": "prueba"})
        self.assertEqual(
            [usuario.username for usuario in respuesta.context["usuarios"]],
            [nombres[User.Rol.COORDINADOR]],
        )
        self.assertContains(respuesta, '<option value="coordinador" selected>Coordinación académica</option>', html=True)

    def test_control_de_usuarios_ordena_todos_los_resultados_antes_de_paginar(self):
        User.objects.bulk_create([
            User(username=f"coordinador_{indice:02d}", rol=User.Rol.COORDINADOR)
            for indice in range(18)
        ])
        url = reverse("administrador:control_usuarios")
        filtros = {"rol": User.Rol.COORDINADOR, "orden": "usuario", "direccion": "desc"}
        respuesta = self.client.get(url, filtros)
        usuarios = respuesta.context["usuarios"]
        self.assertEqual(usuarios[0].username, "coordinador_17")
        self.assertEqual(usuarios[-1].username, "coordinador_03")
        self.assertContains(respuesta, 'aria-sort="descending"')
        self.assertContains(respuesta, 'rol=coordinador&amp;orden=usuario&amp;direccion=desc&amp;page=2')

        segunda = self.client.get(url, {**filtros, "page": 2})
        self.assertEqual(
            [usuario.username for usuario in segunda.context["usuarios"]],
            ["coordinador_02", "coordinador_01", "coordinador_00"],
        )

    def test_admin_puede_editar_y_activar_cuentas_de_personal(self):
        for rol in (User.Rol.COORDINADOR, User.Rol.SECRETARIA_GRUPO, User.Rol.ADMINISTRADOR):
            with self.subTest(rol=rol):
                cuenta = User.objects.create_user(f"prueba_{rol}", rol=rol)
                respuesta = self.client.post(reverse("administrador:editar_usuario", args=[cuenta.id]), {
                    "username": cuenta.username, "first_name": "Ana", "email": f"{rol}@example.test",
                }, headers={"X-Requested-With": "XMLHttpRequest"})
                self.assertEqual(respuesta.status_code, 200)
                cuenta.refresh_from_db()
                self.assertEqual((cuenta.first_name, cuenta.rol), ("Ana", rol))

                estado = reverse("administrador:cambiar_estado_usuario", args=[cuenta.id])
                for activo in (False, True):
                    self.assertRedirects(self.client.post(estado), reverse("administrador:control_usuarios"))
                    cuenta.refresh_from_db()
                    self.assertEqual(cuenta.is_active, activo)

    def test_editar_alumno_sincroniza_la_matricula_y_el_nombre_del_perfil(self):
        alumno = self._solicitud(Solicitud.Estado.PENDIENTE).estudiante
        cuenta = alumno.user
        respuesta = self.client.post(reverse("administrador:editar_usuario", args=[cuenta.id]), {
            "username": "s24000091", "first_name": "María", "apellido_paterno": "De la Rosa",
            "apellido_materno": "Cruz", "email": "",
        }, headers={"X-Requested-With": "XMLHttpRequest"})
        self.assertEqual(respuesta.status_code, 200, respuesta.content)
        cuenta.refresh_from_db()
        alumno.refresh_from_db()
        self.assertEqual(cuenta.username, "S24000091")
        self.assertEqual(alumno.matricula, cuenta.username)
        self.assertEqual(cuenta.get_full_name(), "María De la Rosa Cruz")
        self.assertEqual((alumno.nombres, alumno.apellido_paterno, alumno.apellido_materno),
                         ("María", "De la Rosa", "Cruz"))

    def test_admin_edita_su_cuenta_y_conserva_sesion_al_cambiar_clave(self):
        respuesta = self.client.post(reverse("administrador:editar_usuario", args=[self.admin.id]), {
            "username": self.admin.username, "first_name": "Ana", "password": "Lirio-Faro.29-Montaña",
        }, headers={"X-Requested-With": "XMLHttpRequest"})
        self.assertEqual(respuesta.status_code, 200, respuesta.content)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.check_password("Lirio-Faro.29-Montaña"))
        self.assertEqual(self.client.get(reverse("administrador:control_usuarios")).status_code, 200)
        self.client.post(reverse("administrador:cambiar_estado_usuario", args=[self.admin.id]))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_admin_sin_permiso_django_no_puede_modificar_un_superusuario(self):
        cuenta = User.objects.create_user("superusuario", rol=User.Rol.ADMINISTRADOR, is_superuser=True)
        for destino in ("administrador:editar_usuario", "administrador:cambiar_estado_usuario"):
            with self.subTest(destino=destino):
                self.assertEqual(self.client.post(reverse(destino, args=[cuenta.id])).status_code, 404)
        cuenta.refresh_from_db()
        self.assertTrue(cuenta.is_active)

    # --- Rechazar ----------------------------------------------------------

    def _solicitud(self, estado):
        secretaria = Secretaria.objects.create(
            user=User.objects.create_user("sec", password="x", rol=User.Rol.SECRETARIA_GRUPO)
        )
        estudiante = Estudiante.objects.create(
            user=User.objects.create_user("S24000001", password="x"),
            nombres="Ana", apellido_paterno="P", apellido_materno="L",
            matricula="S24000001", carrera=Estudiante.ProgramaEducativo.LIS,
            secretaria=secretaria,
        )
        return Solicitud.objects.create(
            estudiante=estudiante, tipo_tramite="baja", estado=estado, materia_nrc="1"
        )

    def _rechazar(self, solicitud, cuerpo):
        return self.client.post(
            reverse("administrador:rechazar_solicitud", args=[solicitud.pk]),
            data=cuerpo,
            content_type="application/json",
        )

    def test_rechazar_ya_procesada_responde_409(self):
        solicitud = self._solicitud(Solicitud.Estado.PENDIENTE)
        respuesta = self._rechazar(solicitud, json.dumps({"motivo": "x"}))
        self.assertEqual(respuesta.status_code, 409)
        self.assertIn("ya fue procesada", respuesta.json()["error"])

    def test_rechazar_con_json_que_no_es_objeto(self):
        solicitud = self._solicitud(Solicitud.Estado.PENDIENTE_ACADEMICA)
        self.assertEqual(self._rechazar(solicitud, "[1, 2]").status_code, 400)

    def test_rechazar_solo_por_post(self):
        solicitud = self._solicitud(Solicitud.Estado.PENDIENTE_ACADEMICA)
        respuesta = self.client.get(reverse("administrador:rechazar_solicitud", args=[solicitud.pk]))
        self.assertEqual(respuesta.status_code, 405)

    def test_rechazar_valido(self):
        solicitud = self._solicitud(Solicitud.Estado.PENDIENTE_ACADEMICA)
        self.assertEqual(self._rechazar(solicitud, json.dumps({"motivo": "x"})).status_code, 200)
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.estado, Solicitud.Estado.RECHAZADA_ACADEMICA)
        self.assertContains(
            self.client.get(reverse("administrador:solicitudes_pendientes")),
            "La solicitud se rechazó correctamente.",
        )

    # --- Periodos y calendario por matrícula -------------------------------

    def test_periodo_con_cierre_antes_de_apertura_se_rechaza(self):
        url = reverse("administrador:configurar_altas_bajas")
        respuesta = self.client.post(url, {
            "tipo": "altas",
            "altas-fecha_apertura": "2026-12-01T10:00",
            "altas-fecha_cierre": "2026-01-01T10:00",
        })
        self.assertContains(respuesta, "posterior a la de apertura")
        periodo = PeriodoTramite.objects.get(tipo_tramite="altas")
        self.assertLess(periodo.fecha_apertura, periodo.fecha_cierre + timedelta(seconds=1))

    def test_periodo_guardado_se_muestra_en_el_campo(self):
        url = reverse("administrador:configurar_altas_bajas")
        self.client.post(url, {
            "tipo": "altas",
            "altas-fecha_apertura": "2026-08-01T08:00",
            "altas-fecha_cierre": "2026-08-10T18:00",
        })
        self.assertContains(self.client.get(url), 'value="2026-08-01T08:00"')

    def _calendario(self, prefijo, apertura, cierre):
        return self.client.post(reverse("administrador:configurar_altas_bajas"), {
            "tipo": "calendario_matricula",
            "prefijo_matricula": prefijo,
            "fecha_apertura": apertura,
            "fecha_cierre": cierre,
        })

    def test_calendario_valida_prefijo_y_fechas(self):
        self.client.post(reverse("administrador:configurar_altas_bajas"), {
            "tipo": "altas",
            "altas-fecha_apertura": "2026-08-01T08:00",
            "altas-fecha_cierre": "2026-08-10T18:00",
        })
        self.assertContains(self._calendario("23", "2026-08-02T08:00", "2026-08-03T08:00"), "letra S")
        self.assertContains(self._calendario("S23", "2026-07-02T08:00", "2026-08-03T08:00"), "dentro del periodo")
        self.assertContains(self._calendario("S23", "fecha-mala", "2026-08-03T08:00"), "error-campo")
        self.assertEqual(CalendarioMatricula.objects.count(), 0)

        self._calendario("s23", "2026-08-02T08:00", "2026-08-03T08:00")
        calendario = CalendarioMatricula.objects.get()
        self.assertEqual((calendario.prefijo_matricula, calendario.tipo_tramite), ("S23", "altas"))

    def test_eliminar_calendario_con_id_invalido(self):
        respuesta = self.client.post(
            reverse("administrador:configurar_altas_bajas"),
            {"tipo": "eliminar_calendario", "calendario_id": "abc"},
            follow=True,
        )
        self.assertContains(respuesta, "ya no existe")

    # --- Archivos PDF ------------------------------------------------------

    def test_oferta_rechaza_archivo_que_no_es_pdf(self):
        respuesta = self.client.post(
            reverse("administrador:subir_oferta_pdf"), {"archivo_pdf": pdf_falso()}
        )
        self.assertContains(respuesta, "no es un PDF válido")

    def test_calendario_examenes_valida_carrera_y_pdf(self):
        url = reverse("administrador:configurar_examenes")
        respuesta = self.client.post(
            url, {"carrera_code": "XYZ", "archivo_horario": pdf_falso()}, follow=True
        )
        self.assertContains(respuesta, "Carrera no válida")
        respuesta = self.client.post(
            url, {"carrera_code": "LIS", "archivo_horario": pdf_falso()}, follow=True
        )
        self.assertContains(respuesta, "no es un PDF válido")

    # --- Cupos -------------------------------------------------------------

    def test_cupos_no_redirige_a_otro_sitio(self):
        ee = ExperienciaEducativa.objects.create(nombre="Calculo", carrera="x")
        ExperienciaEducativaOferta.objects.create(experiencia_educativa=ee, nrc="1", cupo=1)
        respuesta = self.client.post(
            reverse("administrador:gestion_cupos"),
            {"nrc": "1", "cupo": "3"},
            HTTP_REFERER="https://sitio-malicioso.com/",
        )
        self.assertRedirects(respuesta, reverse("administrador:gestion_cupos"))
