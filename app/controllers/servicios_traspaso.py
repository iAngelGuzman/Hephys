"""
Servicios transaccionales de Equivalencia/Revalidación de EE (HEP-11 y HEP-12).

La solicitud, el expediente y sus detalles se crean dentro de una sola
transacción: si falla cualquier detalle, no queda una solicitud a medias.
Las transiciones de estado se validan aquí (no solo en la plantilla) para
que una petición manual no pueda saltarse el flujo.
"""

from django.db import transaction
from django.utils import timezone

from app.controllers.excepciones_solicitud import TramiteNoPermitidoError
from app.controllers.resoluciones import emitir_resolucion_traspaso
from app.models.estudiante import Estudiante
from app.models.solicitud import Solicitud
from app.models.traspaso import DetalleTraspaso, EstadoEquivalencia, Traspaso

ESTADOS_EN_TRAMITE_TRASPASO = (
    Solicitud.Estado.PENDIENTE_ACADEMICA,
    Solicitud.Estado.PENDIENTE,
    Solicitud.Estado.PENDIENTE_FIRMA,
)


class TransicionTraspasoInvalida(Exception):
    """La acción solicitada no corresponde al estado actual del expediente."""

    def __init__(self, mensaje, status=409):
        self.mensaje = mensaje
        self.status = status
        super().__init__(mensaje)


def _bloquear_estudiante(estudiante):
    return Estudiante.objects.select_for_update().get(pk=estudiante.pk)


def _solicitud_traspaso_bloqueada(solicitud_id):
    return (
        Solicitud.objects.select_for_update()
        .select_related("estudiante", "traspaso")
        .filter(pk=solicitud_id, tipo_tramite=Solicitud.TipoTramite.TRASPASO)
        .first()
    )


def crear_traspaso(estudiante, datos, detalles):
    """
    Crea la solicitud de Traspaso, su expediente y sus materias.

    ``datos`` es el ``cleaned_data`` de ``TraspasoForm`` y ``detalles`` una
    lista de ``cleaned_data`` de ``DetalleTraspasoForm``. Solo se permite un
    traspaso activo por alumno; el bloqueo del estudiante evita que dos
    envíos simultáneos pasen la comprobación a la vez.
    """
    detalles = [detalle for detalle in detalles if detalle]
    if not detalles:
        raise TramiteNoPermitidoError(
            "Debes registrar al menos una materia de origen para el traspaso."
        )

    with transaction.atomic():
        estudiante = _bloquear_estudiante(estudiante)

        if Solicitud.objects.filter(
            estudiante=estudiante,
            tipo_tramite=Solicitud.TipoTramite.TRASPASO,
            estado__in=ESTADOS_EN_TRAMITE_TRASPASO,
        ).exists():
            raise TramiteNoPermitidoError(
                "Ya tienes un traspaso de asignaturas en revisión. Espera a "
                "que se resuelva antes de enviar otro."
            )

        solicitud = Solicitud.objects.create(
            estudiante=estudiante,
            tipo_tramite=Solicitud.TipoTramite.TRASPASO,
            estado=Solicitud.Estado.PENDIENTE_ACADEMICA,
            observaciones=datos.get("observaciones") or None,
        )
        traspaso = Traspaso.objects.create(
            solicitud=solicitud,
            institucion_origen=datos["institucion_origen"],
            carrera_origen=datos["carrera_origen"],
            promedio_origen=datos.get("promedio_origen"),
            semestre_origen=datos.get("semestre_origen"),
        )

        for detalle in detalles:
            DetalleTraspaso.objects.create(
                traspaso=traspaso,
                materia_origen=detalle["materia_origen"],
                clave_origen=detalle.get("clave_origen") or "",
                creditos_origen=detalle["creditos_origen"],
                calificacion_origen=detalle["calificacion_origen"],
                materia_destino_nombre=(
                    detalle.get("materia_destino_nombre") or ""
                ),
                observaciones=detalle.get("observaciones") or "",
            )

    return solicitud


def _actualizar_equivalencias(traspaso, equivalencias):
    """Aplica el dictamen por materia que envía coordinación."""
    for detalle in traspaso.detalles.select_for_update():
        cambios = (equivalencias or {}).get(detalle.pk, {})
        estado = cambios.get("estado") or detalle.estado_equivalencia
        if estado not in EstadoEquivalencia.values:
            raise TransicionTraspasoInvalida(
                f"Estado de equivalencia no válido para {detalle.materia_origen}.",
                status=400,
            )

        detalle.estado_equivalencia = estado
        detalle.materia_destino_nombre = (
            cambios.get("materia_destino_nombre")
            or detalle.materia_destino_nombre
            or ""
        )
        detalle.creditos_destino = (
            cambios.get("creditos_destino") or detalle.creditos_destino
        )
        detalle.save(
            update_fields=[
                "estado_equivalencia",
                "materia_destino_nombre",
                "creditos_destino",
            ]
        )


def aprobar_traspaso_coordinacion(solicitud_id, revisor, dictamen, equivalencias):
    """
    Coordinación revisa las equivalencias y turna el expediente a la
    Secretaría Académica (PENDIENTE_ACADEMICA -> PENDIENTE).
    """
    dictamen = (dictamen or "").strip()
    if not dictamen:
        raise TransicionTraspasoInvalida(
            "El dictamen de coordinación es obligatorio.", status=400
        )

    with transaction.atomic():
        solicitud = _solicitud_traspaso_bloqueada(solicitud_id)
        if solicitud is None:
            raise TransicionTraspasoInvalida(
                "El expediente de traspaso no existe.", status=404
            )
        if solicitud.estado != Solicitud.Estado.PENDIENTE_ACADEMICA:
            raise TransicionTraspasoInvalida(
                "Este expediente ya fue revisado por coordinación."
            )

        _actualizar_equivalencias(solicitud.traspaso, equivalencias)

        solicitud.estado = Solicitud.Estado.PENDIENTE
        solicitud.revisor = revisor
        solicitud.fecha_dictamen = timezone.now()
        solicitud.dictamen = dictamen
        solicitud.save(
            update_fields=[
                "estado",
                "revisor",
                "fecha_dictamen",
                "dictamen",
            ]
        )

        traspaso = solicitud.traspaso
        traspaso.revisor = revisor
        traspaso.fecha_dictamen = solicitud.fecha_dictamen
        traspaso.dictamen = dictamen
        traspaso.save(
            update_fields=["revisor", "fecha_dictamen", "dictamen"]
        )

    return solicitud


def rechazar_traspaso_coordinacion(solicitud_id, revisor, motivo):
    """Coordinación rechaza el expediente antes de turnarlo."""
    motivo = (motivo or "").strip()
    if not motivo:
        raise TransicionTraspasoInvalida(
            "El motivo del rechazo es obligatorio.", status=400
        )

    with transaction.atomic():
        solicitud = _solicitud_traspaso_bloqueada(solicitud_id)
        if solicitud is None:
            raise TransicionTraspasoInvalida(
                "El expediente de traspaso no existe.", status=404
            )
        if solicitud.estado != Solicitud.Estado.PENDIENTE_ACADEMICA:
            raise TransicionTraspasoInvalida(
                "Este expediente ya fue revisado por coordinación."
            )

        solicitud.estado = Solicitud.Estado.RECHAZADA_ACADEMICA
        solicitud.revisor = revisor
        solicitud.fecha_dictamen = timezone.now()
        solicitud.motivo_rechazo = motivo
        solicitud.dictamen = motivo
        solicitud.save(
            update_fields=[
                "estado",
                "revisor",
                "fecha_dictamen",
                "motivo_rechazo",
                "dictamen",
            ]
        )

        traspaso = solicitud.traspaso
        traspaso.revisor = revisor
        traspaso.fecha_dictamen = solicitud.fecha_dictamen
        traspaso.motivo_rechazo = motivo
        traspaso.dictamen = motivo
        traspaso.save(
            update_fields=[
                "revisor",
                "fecha_dictamen",
                "motivo_rechazo",
                "dictamen",
            ]
        )

    return solicitud


def aprobar_traspaso_academica(solicitud_id, revisor, dictamen):
    """
    Secretaría Académica autoriza el traspaso y emite la resolución PDF
    (PENDIENTE -> ACEPTADA).
    """
    dictamen = (dictamen or "").strip()
    if not dictamen:
        raise TransicionTraspasoInvalida(
            "El dictamen de Secretaría Académica es obligatorio.", status=400
        )

    solicitud = None
    resolucion_emitida = False
    try:
        with transaction.atomic():
            solicitud = _solicitud_traspaso_bloqueada(solicitud_id)
            if solicitud is None:
                raise TransicionTraspasoInvalida(
                    "El expediente de traspaso no existe.", status=404
                )
            if solicitud.estado != Solicitud.Estado.PENDIENTE:
                raise TransicionTraspasoInvalida(
                    "El expediente no está pendiente de Secretaría Académica."
                )

            solicitud.estado = Solicitud.Estado.ACEPTADA
            solicitud.revisor = revisor
            solicitud.fecha_dictamen = timezone.now()
            solicitud.dictamen = dictamen
            emitir_resolucion_traspaso(solicitud, revisor)
            resolucion_emitida = True
            solicitud.save(
                update_fields=[
                    "estado",
                    "revisor",
                    "fecha_dictamen",
                    "dictamen",
                    "documento_resolucion",
                    "hash_resolucion",
                ]
            )

            traspaso = solicitud.traspaso
            traspaso.revisor = revisor
            traspaso.fecha_dictamen = solicitud.fecha_dictamen
            traspaso.dictamen = dictamen
            traspaso.save(
                update_fields=["revisor", "fecha_dictamen", "dictamen"]
            )
    except Exception:
        if resolucion_emitida:
            solicitud.documento_resolucion.delete(save=False)
        raise

    return solicitud


def rechazar_traspaso_academica(solicitud_id, revisor, motivo):
    """Secretaría Académica rechaza el traspaso turnado por coordinación."""
    motivo = (motivo or "").strip()
    if not motivo:
        raise TransicionTraspasoInvalida(
            "El motivo del rechazo es obligatorio.", status=400
        )

    with transaction.atomic():
        solicitud = _solicitud_traspaso_bloqueada(solicitud_id)
        if solicitud is None:
            raise TransicionTraspasoInvalida(
                "El expediente de traspaso no existe.", status=404
            )
        if solicitud.estado != Solicitud.Estado.PENDIENTE:
            raise TransicionTraspasoInvalida(
                "El expediente no está pendiente de Secretaría Académica."
            )

        solicitud.estado = Solicitud.Estado.RECHAZADA_ACADEMICA
        solicitud.revisor = revisor
        solicitud.fecha_dictamen = timezone.now()
        solicitud.motivo_rechazo = motivo
        solicitud.dictamen = motivo
        solicitud.save(
            update_fields=[
                "estado",
                "revisor",
                "fecha_dictamen",
                "motivo_rechazo",
                "dictamen",
            ]
        )

        traspaso = solicitud.traspaso
        traspaso.revisor = revisor
        traspaso.fecha_dictamen = solicitud.fecha_dictamen
        traspaso.motivo_rechazo = motivo
        traspaso.dictamen = motivo
        traspaso.save(
            update_fields=[
                "revisor",
                "fecha_dictamen",
                "motivo_rechazo",
                "dictamen",
            ]
        )

    return solicitud
