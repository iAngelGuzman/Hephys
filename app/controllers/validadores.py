"""Validaciones de archivos que suben alumnos y administradores."""

from io import BytesIO

import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException

from django.core.exceptions import ValidationError

TAMANO_MAXIMO_PDF_MB = 10


def validar_archivo_pdf(
    archivo, tamano_maximo_mb=TAMANO_MAXIMO_PDF_MB, *, comprobar_estructura=False
):
    """
    Revisa que el archivo sea realmente un PDF y no pese demasiado.

    No se confía en la extensión ni en el tipo que manda el navegador (los
    dos se pueden falsificar): se leen los primeros bytes, que en todo PDF
    empiezan con "%PDF-". Inglés exige además abrir la estructura y las
    páginas; los lectores de los trámites heredados conservan su validación.
    """
    if not archivo.name.lower().endswith(".pdf"):
        raise ValidationError("El archivo debe ser un documento PDF.")

    if archivo.size > tamano_maximo_mb * 1024 * 1024:
        raise ValidationError(f"El archivo no debe pesar más de {tamano_maximo_mb} MB.")

    archivo.seek(0)
    encabezado = archivo.read(5)
    archivo.seek(0)
    if encabezado != b"%PDF-":
        raise ValidationError("El archivo no es un PDF válido o está dañado.")

    if comprobar_estructura:
        mensaje = (
            "El archivo no es un PDF válido, está dañado o requiere contraseña. "
            "Adjunta un PDF legible y sin contraseña."
        )
        try:
            # Se usa una copia para que el lector no cierre el archivo subido.
            contenido = archivo.read()
            if not contenido.rstrip().endswith(b"%%EOF"):
                raise ValidationError(mensaje)
            with pdfplumber.open(BytesIO(contenido)) as documento:
                if documento.doc.encryption or not documento.pages:
                    raise ValidationError(mensaje)
                for pagina in documento.pages:
                    # El contenido se analiza de forma diferida; abrir el
                    # catálogo solamente no detecta páginas ilegibles.
                    _ = pagina.layout
        except (PdfminerException, ValueError, TypeError, KeyError, IndexError) as error:
            raise ValidationError(mensaje) from error
        finally:
            archivo.seek(0)

    return archivo
