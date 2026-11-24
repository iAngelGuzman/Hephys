from django.urls import path

from app.views import coordinacion as views

app_name = "coordinacion"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("historial/", views.historial, name="historial"),
    path(
        "traspaso/<int:solicitud_id>/",
        views.detalle_traspaso,
        name="detalle_traspaso",
    ),
    path(
        "traspaso/<int:solicitud_id>/aprobar/",
        views.aprobar_traspaso,
        name="aprobar_traspaso",
    ),
    path(
        "traspaso/<int:solicitud_id>/rechazar/",
        views.rechazar_traspaso,
        name="rechazar_traspaso",
    ),
]
