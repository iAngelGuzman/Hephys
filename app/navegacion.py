"""Destinos de inicio y jerarquía de navegación del portal."""

from app.models.solicitud import TipoTramite
from app.models.usuario import User


PAGINA_INICIO_POR_ROL = {
    User.Rol.ALUMNO: "solicitud:lista_tramites",
    User.Rol.SECRETARIA_GRUPO: "secretaria:dashboard",
    User.Rol.COORDINADOR: "coordinacion:dashboard",
    User.Rol.ADMINISTRADOR: "administrador:dashboard",
}

# Etiqueta, icono y destino de cada sección.
MENUS = {
    User.Rol.ALUMNO: (
        ("Trámites escolares", "fa-grip", "solicitud:lista_tramites"),
        ("Mis solicitudes", "fa-folder-open", "estudiante:mis_solicitudes"),
        ("Historial de solicitudes", "fa-clock-rotate-left", "estudiante:historial_solicitudes"),
    ),
    User.Rol.SECRETARIA_GRUPO: (
        ("Solicitudes pendientes", "fa-inbox", "secretaria:dashboard"),
        ("Historial de solicitudes", "fa-clock-rotate-left", "secretaria:historial_solicitudes"),
    ),
    User.Rol.ADMINISTRADOR: (
        ("Configuración académica", "fa-sliders", "administrador:dashboard"),
        ("Control de usuarios", "fa-users", "administrador:control_usuarios"),
        ("Solicitudes pendientes", "fa-inbox", "administrador:solicitudes_pendientes"),
        ("Historial de solicitudes", "fa-clock-rotate-left", "administrador:historial_solicitudes"),
        ("Resultados de estudiantes", "fa-chart-column", "administrador:resultados_estudiantes"),
    ),
    User.Rol.COORDINADOR: (
        ("Equivalencias pendientes", "fa-file-circle-check", "coordinacion:dashboard"),
        ("Historial de equivalencias", "fa-clock-rotate-left", "coordinacion:historial"),
    ),
}

# Cada subsección declara su etiqueta y su página superior.
SUBSECCIONES = {
    "administrador:configurar_examenes": ("Horarios de exámenes", "administrador:dashboard"),
    "administrador:configurar_altas_bajas": ("Altas y bajas", "administrador:dashboard"),
    "administrador:subir_oferta_pdf": ("Subir oferta educativa", "administrador:configurar_altas_bajas"),
    "administrador:gestion_cupos": ("Gestión de cupos", "administrador:configurar_altas_bajas"),
    "solicitud:solicitar_ingles": ("Acreditación de inglés", "solicitud:lista_tramites"),
    "solicitud:solicitar_traspaso": (TipoTramite.TRASPASO.label, "solicitud:lista_tramites"),
    "coordinacion:detalle_traspaso": ("Expediente de equivalencia", "coordinacion:dashboard"),
}

TITULOS_POR_RUTA = {
    **{vista: etiqueta for secciones in MENUS.values() for etiqueta, _, vista in secciones},
    **{vista: etiqueta for vista, (etiqueta, _) in SUBSECCIONES.items()},
    "usuario:login": "Iniciar sesión",
    "usuario:registrar_alumno": "Crear cuenta de estudiante",
    "usuario:recuperar_contrasena": "Recuperar contraseña",
    "usuario:recuperacion_enviada": "Revisa tu correo",
    "usuario:nueva_contrasena": "Crear nueva contraseña",
    "usuario:recuperacion_completa": "Contraseña actualizada",
}
