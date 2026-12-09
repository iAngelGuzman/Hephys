from django.contrib import messages
from django.forms import formset_factory
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from app.controllers.decoradores import rol_requerido
from app.models.estudiante import Estudiante
from app.models.usuario import User
from app.navegacion import TITULOS_POR_RUTA
from app.views.forms.solicitud import SolicitudInglesForm
from app.views.forms.traspaso import DetalleTraspasoForm, TraspasoForm

DetalleTraspasoFormSet = formset_factory(
    DetalleTraspasoForm,
    extra=2,
    min_num=1,
    validate_min=True,
)


@rol_requerido(User.Rol.ALUMNO)
def lista_tramites(request):
    tramites = [
        {
            "titulo": "Justificante Médico",
            "descripcion": "Documento que certifica una inasistencia por motivos de salud.",
            "icono": "Justificantes.jpg",
            "icono_fa": "fa-notes-medical",
        },
        {
            "titulo": "Constancia de Estudios",
            "descripcion": (
                "Documento oficial que acredita tu inscripción en la Universidad "
                "y que estás cursando un programa educativo."
            ),
            "icono": "certificate.jpg",
            "icono_fa": "fa-file-circle-check",
        },
        {
            "titulo": "Examen Extraordinario y Título de Suficiencia",
            "descripcion": "Solicitud para presentar evaluaciones extraordinarias o de título de suficiencia.",
            "icono": "Exam.jpg",
            "icono_fa": "fa-pen-to-square",
        },
        {
            "titulo": "Altas / Bajas de Experiencias Educativas",
            "descripcion": "Solicitud para dar de alta o baja materias inscritas.",
            "icono": "course.jpg",
            "icono_fa": "fa-arrow-right-arrow-left",
        },
        {
            "titulo": TITULOS_POR_RUTA["solicitud:solicitar_ingles"],
            "descripcion": (
                "Envía tu comprobante PDF para iniciar el trámite de "
                "acreditación de Inglés."
            ),
            "icono": "certificate.jpg",
            "icono_fa": "fa-language",
            "url": reverse("solicitud:solicitar_ingles"),
        },
        {
            "titulo": TITULOS_POR_RUTA["solicitud:solicitar_traspaso"],
            "descripcion": (
                "Registra materias cursadas en otra institución para solicitar "
                "su equivalencia en tu programa educativo."
            ),
            "icono": "course.jpg",
            "icono_fa": "fa-book-open",
            "url": reverse("solicitud:solicitar_traspaso"),
        },
    ]
    return render(request, "solicitud/tramites.html", {"tramites": tramites})


@rol_requerido(User.Rol.ALUMNO)
def solicitar_ingles(request):
    """
    Formulario de Acreditación de Inglés (HEP-09).

    El formulario valida contenido y estructura PDF. El servicio genera el
    nombre UUID y hash SHA-256 y coordina la transacción y los archivos; la
    vista muestra los errores y confirma el envío.
    """
    from app.controllers.excepciones_solicitud import TramiteNoPermitidoError
    from app.controllers.servicios_solicitud import crear_solicitud_ingles

    estudiante = get_object_or_404(Estudiante, user=request.user)

    if request.method == "POST":
        form = SolicitudInglesForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                crear_solicitud_ingles(estudiante, form)
            except TramiteNoPermitidoError as error:
                form.add_error(None, str(error))
            else:
                messages.success(
                    request,
                    "Solicitud de Acreditación de Inglés enviada correctamente.",
                )
                return redirect("estudiante:mis_solicitudes")
    else:
        form = SolicitudInglesForm()

    return render(request, "solicitud/ingles.html", {"form": form})


@rol_requerido(User.Rol.ALUMNO)
def solicitar_traspaso(request):
    """
    Formulario de Equivalencia/Revalidación de EE.

    El alumno captura la procedencia y una o varias materias con su
    calificación. La solicitud, el expediente y los detalles se guardan en
    una sola transacción en ``crear_traspaso``.
    """
    from app.controllers.excepciones_solicitud import TramiteNoPermitidoError
    from app.controllers.servicios_traspaso import crear_traspaso

    estudiante = get_object_or_404(Estudiante, user=request.user)

    if request.method == "POST":
        form = TraspasoForm(request.POST)
        formset = DetalleTraspasoFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            detalles = [
                detalle.cleaned_data
                for detalle in formset.forms
                if detalle.cleaned_data
                and detalle.cleaned_data.get("materia_origen")
            ]
            try:
                crear_traspaso(estudiante, form.cleaned_data, detalles)
            except TramiteNoPermitidoError as error:
                form.add_error(None, str(error))
            else:
                messages.success(
                    request,
                    "Solicitud de Equivalencia/Revalidación enviada correctamente.",
                )
                return redirect("estudiante:mis_solicitudes")
    else:
        form = TraspasoForm()
        formset = DetalleTraspasoFormSet()

    return render(
        request,
        "solicitud/traspaso.html",
        {"form": form, "formset": formset},
    )
