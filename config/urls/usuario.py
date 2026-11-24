from django.contrib.auth.views import LogoutView, PasswordResetCompleteView, PasswordResetDoneView
from django.urls import path
from app.views import autenticacion as views

app_name = "usuario"
urlpatterns = [
    path(
        "login/",
        views.login_usuario,
        name="login",
    ),
    path(
        "logout/",
        LogoutView.as_view(next_page="usuario:login"),
        name="logout",
    ),
    path("registro/", views.registrar_alumno, name="registrar_alumno"),
    path("recuperar-contrasena/", views.RecuperarContrasenaView.as_view(), name="recuperar_contrasena"),
    path(
        "recuperar-contrasena/enviada/",
        PasswordResetDoneView.as_view(template_name="usuario/recuperacion_enviada.html"),
        name="recuperacion_enviada",
    ),
    path(
        "recuperar-contrasena/completa/",
        PasswordResetCompleteView.as_view(template_name="usuario/recuperacion_completa.html"),
        name="recuperacion_completa",
    ),
    path(
        "recuperar-contrasena/<uidb64>/<token>/",
        views.NuevaContrasenaView.as_view(),
        name="nueva_contrasena",
    ),
]
