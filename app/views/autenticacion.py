from django.conf import settings
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import PasswordResetConfirmView, PasswordResetView
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.cache import never_cache
from django.utils.http import url_has_allowed_host_and_scheme

from app.models.estudiante import Estudiante
from app.models.usuario import User
from app.views.forms.usuario import (
    InicioSesionForm, NuevaContrasenaForm, RecuperarContrasenaForm, RegistroAlumnoForm,
)
from app.controllers.limite_intentos import (
    MINUTOS_BLOQUEO,
    esta_bloqueado,
    limpiar_intentos,
    permitir_recuperacion,
    registrar_intento_fallido,
)
from app.navegacion import PAGINA_INICIO_POR_ROL


COOKIE_USUARIO_RECORDADO = "hephys_usuario_recordado"
VIGENCIA_USUARIO_RECORDADO = 30 * 24 * 60 * 60


class RecuperarContrasenaView(PasswordResetView):
    form_class = RecuperarContrasenaForm
    template_name = "usuario/recuperar_contrasena.html"
    email_template_name = "usuario/correos/recuperar_contrasena.txt"
    subject_template_name = "usuario/correos/asunto_recuperacion.txt"
    success_url = reverse_lazy("usuario:recuperacion_enviada")

    def form_valid(self, form):
        if not permitir_recuperacion(
            self.request, form.cleaned_data["matricula"], form.cleaned_data["email"]
        ):
            return HttpResponseRedirect(self.get_success_url())
        self.extra_email_context = {"origen": settings.PASSWORD_RESET_ORIGIN}
        return super().form_valid(form)


class NuevaContrasenaView(PasswordResetConfirmView):
    form_class = NuevaContrasenaForm
    template_name = "usuario/nueva_contrasena.html"
    success_url = reverse_lazy("usuario:recuperacion_completa")

    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST":
            with transaction.atomic():
                return super().dispatch(request, *args, **kwargs)
        return super().dispatch(request, *args, **kwargs)

    def get_user(self, uidb64):
        usuario = super().get_user(uidb64)
        if usuario is not None and self.request.method == "POST":
            usuario = User.objects.select_for_update().filter(pk=usuario.pk).first()
        if usuario is not None and usuario.is_active and usuario.has_usable_password():
            return usuario


def _url_siguiente_segura(request):
    """
    Regresa el ?next= (a dónde quería entrar antes de pedir login) solo si
    apunta a este mismo sitio; así nadie puede usar el login para mandar
    al usuario a una página externa.
    """
    siguiente = request.POST.get("next") or request.GET.get("next")
    if siguiente and url_has_allowed_host_and_scheme(
        siguiente,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return siguiente
    return None


@never_cache
def login_usuario(request):
    if request.user.is_authenticated and request.user.rol in PAGINA_INICIO_POR_ROL:
        return redirect(PAGINA_INICIO_POR_ROL[request.user.rol])

    if request.method == "POST":
        form = InicioSesionForm(request.POST)
    else:
        recordado = request.get_signed_cookie(
            COOKIE_USUARIO_RECORDADO, default="", max_age=VIGENCIA_USUARIO_RECORDADO
        )
        form = InicioSesionForm(initial={"matricula": recordado, "recordar_usuario": bool(recordado)})
    contexto = {"form": form}
    if not form.is_valid():
        if form.errors:
            contexto["error_acceso"] = (
                "Ingresa tu usuario y contraseña."
                if len(form.errors) > 1
                else next(iter(form.errors.values()))[0]
            )
            for nombre in form.errors:
                form.fields[nombre].widget.attrs["aria-describedby"] = "error-acceso"
        return render(request, "usuario/login.html", contexto)

    identificador = form.cleaned_data["matricula"]
    password = form.cleaned_data["password"]

    if esta_bloqueado(request, identificador):
        contexto["error_acceso"] = (
            f"Demasiados intentos fallidos. Espera {MINUTOS_BLOQUEO} min."
        )
        return render(request, "usuario/login.html", contexto, status=429)

    # Los alumnos inician sesión con su matrícula (sin importar mayúsculas);
    # secretarias y administradores, con su nombre de usuario.
    estudiante = (
        Estudiante.objects.select_related("user")
        .filter(matricula__iexact=identificador)
        .first()
    )
    username = estudiante.user.username if estudiante else identificador

    usuario = authenticate(request, username=username, password=password)

    if usuario is None or usuario.rol not in PAGINA_INICIO_POR_ROL:
        registrar_intento_fallido(request, identificador)
        contexto["error_acceso"] = "Usuario y/o contraseña incorrectos."
        contexto["credenciales_invalidas"] = True
        return render(request, "usuario/login.html", contexto)

    limpiar_intentos(request, identificador)
    login(request, usuario)
    respuesta = redirect(
        _url_siguiente_segura(request) or PAGINA_INICIO_POR_ROL[usuario.rol]
    )
    ruta_login = reverse("usuario:login")
    if form.cleaned_data["recordar_usuario"]:
        respuesta.set_signed_cookie(
            COOKIE_USUARIO_RECORDADO,
            identificador,
            max_age=VIGENCIA_USUARIO_RECORDADO,
            path=ruta_login,
            httponly=True,
            secure=request.is_secure(),
            samesite="Lax",
        )
    elif COOKIE_USUARIO_RECORDADO in request.COOKIES:
        respuesta.delete_cookie(COOKIE_USUARIO_RECORDADO, path=ruta_login, samesite="Lax")
    return respuesta


def registrar_alumno(request):
    exito = False
    if request.method == "POST":
        form = RegistroAlumnoForm(request.POST)
        if form.is_valid():
            form.save()
            exito = True
            form = RegistroAlumnoForm()
    else:
        form = RegistroAlumnoForm()

    return render(request, "usuario/registrar_alumno.html", {"form": form, "exito": exito})
