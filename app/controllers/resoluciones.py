import hashlib
import uuid
import secrets

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings

from django.core.files.base import ContentFile

from app.models.solicitud import Solicitud

ANCHO_PAGINA = 612
ALTO_PAGINA = 792
MARGEN = 50
LINEAS_POR_PAGINA = 42


def _texto_pdf(texto):
    """Convierte una cadena a una cadena literal PDF escapada."""
    datos = str(texto).encode("cp1252", "replace")
    datos = (
        datos.replace(b"\\", b"\\\\")
        .replace(b"(", b"\\(")
        .replace(b")", b"\\)")
        .replace(b"\r", b"")
        .replace(b"\n", b" ")
    )
    return b"(" + datos + b")"


def _contenido_pagina(lineas):
    """Arma el flujo de contenido de una página con las líneas indicadas."""
    partes = [b"BT", b"/F1 11 Tf", b"14 TL"]
    x = MARGEN
    y = ALTO_PAGINA - MARGEN
    partes.append(f"{x} {y} Td".encode("ascii"))

    for linea in lineas:
        partes.append(_texto_pdf(linea) + b" Tj")
        partes.append(b"T*")

    partes.append(b"ET")
    return b"\n".join(partes)


def generar_pdf(lineas):
    """
    Genera un PDF válido de una o varias páginas a partir de líneas de texto.

    Regresa ``bytes``. Las líneas que exceden el espacio de una página pasan
    a la siguiente, para no perder detalles del expediente.
    """
    lineas = [str(linea) for linea in lineas] or [""]
    paginas = [
        lineas[i : i + LINEAS_POR_PAGINA]
        for i in range(0, len(lineas), LINEAS_POR_PAGINA)
    ] or [[""]]

    # Objetos: 1 catálogo, 2 páginas, 3 fuente, luego (página, contenido) por
    # cada página. Los números se calculan conforme se construyen.
    objetos = []
    objetos.append(b"<< /Type /Catalog /Pages 2 0 R >>")

    ids_paginas = []
    ids_contenidos = []
    siguiente = 4
    for _ in paginas:
        ids_paginas.append(siguiente)
        ids_contenidos.append(siguiente + 1)
        siguiente += 2

    kids = " ".join(f"{obj_id} 0 R" for obj_id in ids_paginas)
    objetos.append(
        f"<< /Type /Pages /Kids [{kids}] /Count {len(paginas)} >>".encode("ascii")
    )
    objetos.append(
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
    )

    for pagina, contenido in zip(paginas, ids_contenidos):
        contenido_pagina = _contenido_pagina(pagina)
        objetos.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {ANCHO_PAGINA} {ALTO_PAGINA}] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {contenido} 0 R >>"
            ).encode("ascii")
        )
        objetos.append(
            b"<< /Length "
            + str(len(contenido_pagina)).encode("ascii")
            + b" >>\nstream\n"
            + contenido_pagina
            + b"\nendstream"
        )

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for numero, objeto in enumerate(objetos, start=1):
        offsets.append(len(pdf))
        pdf += f"{numero} 0 obj\n".encode("ascii")
        pdf += objeto
        pdf += b"\nendobj\n"

    posicion_xref = len(pdf)
    pdf += f"xref\n0 {len(objetos) + 1}\n".encode("ascii")
    pdf += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        pdf += f"{offset:010d} 00000 n \n".encode("ascii")
    pdf += (
        f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
        f"startxref\n{posicion_xref}\n%%EOF\n"
    ).encode("ascii")

    return bytes(pdf)


def _lineas_resolucion(solicitud, revisor, tipo_documento):
    estudiante = solicitud.estudiante
    nombre = " ".join(
        parte
        for parte in (
            estudiante.nombres,
            estudiante.apellido_paterno,
            estudiante.apellido_materno,
        )
        if parte
    )
    fecha = solicitud.fecha_dictamen or solicitud.fecha_actualizacion

    lineas = [
        "HEPHYS - SISTEMA DE TRAMITES ACADEMICOS",
        "RESOLUCION DE SOLICITUD",
        "",
        f"Tipo de documento: {tipo_documento}",
        f"Folio: {solicitud.folio or solicitud.id}",
        f"Matricula: {estudiante.matricula}",
        f"Estudiante: {nombre}",
        f"Programa educativo: {estudiante.carrera}",
        "",
        f"Dictamen: {solicitud.dictamen or 'Sin dictamen registrado.'}",
        f"Responsable: {getattr(revisor, 'nombre', None) or revisor or 'No registrado'}",
        f"Fecha: {fecha.strftime('%d/%m/%Y %H:%M') if fecha else 'No registrada'}",
    ]

    traspaso = getattr(solicitud, "traspaso", None)
    if traspaso is not None:
        lineas += [
            "",
            f"Institucion de origen: {traspaso.institucion_origen}",
            f"Carrera de origen: {traspaso.carrera_origen}",
            "",
            "Materias y equivalencias:",
        ]
        for detalle in traspaso.detalles.all():
            lineas.append(
                f"- {detalle.materia_origen} ({detalle.creditos_origen} creditos, "
                f"calificacion {detalle.calificacion_origen}): "
                f"{detalle.get_estado_equivalencia_display()}"
                + (
                    f" -> {detalle.materia_destino_nombre}"
                    if detalle.materia_destino_nombre
                    else ""
                )
            )

    lineas += [
        "",
        "Documento generado automaticamente por Hephys.",
        "La huella SHA-256 del archivo se registra para verificar su integridad.",
        "Este documento no contiene una firma digital.",
    ]
    return lineas


def _cifrador():
    clave = bytes.fromhex(settings.HEPHYS_RESOLUTION_KEY)
    if len(clave) != 32:
        raise ValueError("Se requiere una clave de resolución de 256 bits.")
    return AESGCM(clave)


def descifrar_resolucion(contenido, solicitud_id):
    return _cifrador().decrypt(contenido[:12], contenido[12:], str(solicitud_id).encode())


def emitir_resolucion(solicitud, revisor, tipo_documento):
    """
    Genera y guarda el PDF de resolución de ``solicitud``.

    Debe llamarse dentro de la transacción que cambia el estado. Tras
    emitir el PDF, el servicio que lo llamó se encarga de retirarlo si
    la transacción falla. Regresa el hash SHA-256 del PDF.
    """
    pdf = generar_pdf(_lineas_resolucion(solicitud, revisor, tipo_documento))
    nombre = f"{uuid.uuid4().hex}.pdf"

    contenido = pdf
    if solicitud.tipo_tramite == Solicitud.TipoTramite.INGLES:
        nonce = secrets.token_bytes(12)
        contenido = nonce + _cifrador().encrypt(nonce, pdf, str(solicitud.pk).encode())
        nombre += ".enc"
    solicitud.documento_resolucion.save(nombre, ContentFile(contenido), save=False)

    solicitud.hash_resolucion = hashlib.sha256(pdf).hexdigest()
    return solicitud.hash_resolucion


def emitir_resolucion_ingles(solicitud, revisor):
    return emitir_resolucion(
        solicitud, revisor, "Acreditacion de Ingles"
    )


def emitir_resolucion_traspaso(solicitud, revisor):
    return emitir_resolucion(
        solicitud, revisor, solicitud.get_tipo_tramite_display()
    )
