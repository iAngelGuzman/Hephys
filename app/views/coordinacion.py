"""
Panel de coordinación académica para Traspaso de Asignaturas (HEP-13).

Coordinación revisa las materias de origen, marca su equivalencia y turna el
expediente a la Secretaría Académica. Todas las acciones se validan en el
servidor: el rol se comprueba con ``rol_requerido`` y la transición de estado
con ``app.controllers.servicios_traspaso``.
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from app.controllers.decoradores import rol_requerido
from app.controllers.servicios_traspaso import (
    TransicionTraspasoInvalida,
    aprobar_traspaso_coordinacion,
    rechazar_traspaso_coordinacion,
)
from app.models.solicitud import Solicitud
from app.models.traspaso import EstadoEquivalencia
from app.models.usuario import User

TRASPASOS_PENDIENTES = (
    Solicitud.TipoTramite.TRASPASO,
    Solicitud.Estado.PENDIENTE_ACADEMICA,
)
TRASPASOS_RESUELTOS = (
    Solicitud.Estado.ACEPTADA,
    Solicitud.Estado.RECHAZADA_ACADEMICA,
)


def _base_traspasos():
    return (
        Solicitud.objects.filter(tipo_tramite=Solicitud.TipoTramite.TRASPASO)
        .select_related("estudiante", "traspaso", "revisor")
        .prefetch_related("traspaso__detalles")
        .order_by("-fecha_solicitud")
    )


@rol_requerido(User.Rol.COORDINADOR)
@require_GET
def dashboard(request):
    pendientes = _base_traspasos().filter(
        estado=Solicitud.Estado.PENDIENTE_ACADEMICA
    )
    return render(
        request,
        "coordinacion/dashboard.html",
        {"solicitudes": pendientes},
    )


@rol_requerido(User.Rol.COORDINADOR)
@require_GET
def historial(request):
    resueltos = _base_traspasos().filter(estado__in=TRASPASOS_RESUELTOS)
    return render(
        request,
        "coordinacion/historial.html",
        {"solicitudes": resueltos},
    )


@rol_requerido(User.Rol.COORDINADOR)
@require_GET
def detalle_traspaso(request, solicitud_id):
    solicitud = get_object_or_404(
        _base_traspasos(), pk=solicitud_id
    )
    return render(
        request,
        "coordinacion/detalle_traspaso.html",
        {
            "solicitud": solicitud,
            "traspaso": solicitud.traspaso,
            "detalles": solicitud.traspaso.detalles.all(),
            "estados_equivalencia": EstadoEquivalencia.choices,
            "puede_dictaminar": (
                solicitud.estado == Solicitud.Estado.PENDIENTE_ACADEMICA
            ),
        },
    )


def _equivalencias_desde_post(request, detalles):
    equivalencias = {}
    for detalle in detalles:
        equivalencias[detalle.pk] = {
            "estado": request.POST.get(
                f"estado_{detalle.pk}", detalle.estado_equivalencia
            ),
            "materia_destino_nombre": request.POST.get(
                f"materia_destino_{detalle.pk}", ""
            ).strip(),
            "creditos_destino": request.POST.get(
                f"creditos_destino_{detalle.pk}", ""
            ).strip()
            or None,
        }
    return equivalencias


@rol_requerido(User.Rol.COORDINADOR)
@require_POST
def aprobar_traspaso(request, solicitud_id):
    solicitud = get_object_or_404(
        _base_traspasos(), pk=solicitud_id
    )
    dictamen = request.POST.get("dictamen", "").strip()
    equivalencias = _equivalencias_desde_post(
        request, solicitud.traspaso.detalles.all()
    )

    try:
        aprobar_traspaso_coordinacion(
            solicitud.id, request.user, dictamen, equivalencias
        )
    except TransicionTraspasoInvalida as error:
        messages.error(request, error.mensaje)
        return redirect("coordinacion:detalle_traspaso", solicitud_id)

    messages.success(
        request,
        "Traspaso dictaminado y turnado a Secretaría Académica.",
    )
    return redirect("coordinacion:dashboard")


@rol_requerido(User.Rol.COORDINADOR)
@require_POST
def rechazar_traspaso(request, solicitud_id):
    solicitud = get_object_or_404(
        _base_traspasos(), pk=solicitud_id
    )
    motivo = request.POST.get("motivo", "").strip()

    try:
        rechazar_traspaso_coordinacion(
            solicitud.id, request.user, motivo
        )
    except TransicionTraspasoInvalida as error:
        messages.error(request, error.mensaje)
        return redirect("coordinacion:detalle_traspaso", solicitud_id)

    messages.success(request, "Traspaso rechazado por coordinación.")
    return redirect("coordinacion:dashboard")
