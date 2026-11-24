from django.urls import path
from app.views import tramites as views

app_name = "solicitud"

urlpatterns = [
    path(
        "lista-tramites/",
        views.lista_tramites,
        name="lista_tramites",
    ),
    path(
        "ingles/",
        views.solicitar_ingles,
        name="solicitar_ingles",
    ),
    path(
        "traspaso/",
        views.solicitar_traspaso,
        name="solicitar_traspaso",
    ),
]
