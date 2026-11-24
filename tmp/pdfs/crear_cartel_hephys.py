from math import cos, sin, radians
from pathlib import Path
from PIL import Image, ImageFont
from reportlab.lib.utils import ImageReader
import re

import pypdfium2 as pdfium
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf"
OUTPUT.mkdir(parents=True, exist_ok=True)
PDF = OUTPUT / "cartel-hephys-90x120.pdf"
PREVIEW = OUTPUT / "cartel-hephys-90x120.png"

pdfmetrics.registerFont(TTFont("Segoe", "C:/Windows/Fonts/segoeui.ttf"))
pdfmetrics.registerFont(TTFont("SegoeBold", "C:/Windows/Fonts/segoeuib.ttf"))
pdfmetrics.registerFontFamily("Segoe", normal="Segoe", bold="SegoeBold")
pdfmetrics.registerFont(TTFont(
    "FontAwesome",
    str(ROOT / "public/static/vendor/fontawesome/webfonts/fa-solid-900.ttf"),
))
icon_css = (ROOT / "public/static/vendor/fontawesome/css/fontawesome.min.css").read_text(encoding="utf-8")
ICON_CODES = {}
for selectors, codepoint in re.findall(r'([^{}]+)\{--fa:"\\([0-9a-fA-F]+)"\}', icon_css):
    for selector in selectors.split(","):
        ICON_CODES[selector.removeprefix(".fa-")] = chr(int(codepoint, 16))

W, H = 900, 1200
SCALE = 90 * cm / W
TYPE_SCALE = 0.875
NAVY = "#103968"
BLUE = "#1553A2"
GREEN = "#08754D"
INK = "#19344F"
MUTED = "#4D657B"
LINE = "#D7E1EB"
PALE = "#EFF5FA"
WHITE = "#FFFFFF"

c = canvas.Canvas(str(PDF), pagesize=(90 * cm, 120 * cm))
TITLE = 'Sistema Web para la Gestión de Trámites Escolares en la Facultad de Estadística e Informática'
c.setTitle(TITLE)
c.setAuthor("José Ángel Guzmán Zavaleta")
c.setSubject("Propuesta de presentación del proyecto en la Facultad de Estadística e Informática")
c.scale(SCALE, SCALE)


def rect(x, top, width, height, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - top - height, width, height, fill=1, stroke=0)


def line(x1, top1, x2, top2, color=LINE, width=1):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x1, H - top1, x2, H - top2)


# Medir la tinta respecto de la línea base incluye acentos y descendentes.
heading_fonts = {
    name: ImageFont.truetype(pdfmetrics.getFont(name).face.filename, 1024)
    for name in ("SegoeBold", "FontAwesome")
}


def aligned_label(title, glyph, icon_x, title_x, center, size, icon_size, color, icon_color):
    for content, font, points, x, ink in [
        (ICON_CODES[glyph], "FontAwesome", icon_size, icon_x, icon_color),
        (title, "SegoeBold", size * TYPE_SCALE, title_x, color),
    ]:
        _, upper, _, lower = heading_fonts[font].getbbox(content, anchor="ls")
        baseline = H - center + (upper + lower) * points / 2048
        c.setFillColor(HexColor(ink))
        c.setFont(font, points)
        draw = c.drawCentredString if font == "FontAwesome" else c.drawString
        draw(x, baseline, content)


def polygon(points, color):
    path = c.beginPath()
    path.moveTo(points[0][0], H - points[0][1])
    for x, top in points[1:]:
        path.lineTo(x, H - top)
    path.close()
    c.setFillColor(HexColor(color))
    c.drawPath(path, stroke=0, fill=1)


def text(content, x, top, width, size=17, color=INK, bold=False, max_height=None, alignment=TA_LEFT):
    font_size = size * TYPE_SCALE
    style = ParagraphStyle(
        "poster",
        fontName="SegoeBold" if bold else "Segoe",
        fontSize=font_size,
        leading=font_size * 1.38,
        textColor=HexColor(color),
        alignment=alignment,
        spaceAfter=0,
    )
    paragraph = Paragraph(content, style)
    _, height = paragraph.wrap(width, H)
    if max_height is not None and height > max_height:
        raise ValueError(f"Texto demasiado alto ({height}) para {content}")
    if top + height > H - 8:
        raise ValueError(f"Texto fuera del cartel: {content}")
    paragraph.drawOn(c, x, H - top - height)
    return height


assets = ROOT / "tmp/pdfs"
rect(0, 0, W, H, WHITE)
for filename, x in [("logo-uv-con-nombre.png", 43), ("logo-fei-con-nombre.png", 773)]:
    c.drawImage(str(assets / filename), x, H - 76, 84, 67, preserveAspectRatio=True, mask="auto")
text("UNIVERSIDAD VERACRUZANA", 150, 10, 600, 23, NAVY, True, alignment=TA_CENTER)
text("FACULTAD DE ESTADÍSTICA E INFORMÁTICA", 150, 44, 600, 16, MUTED, alignment=TA_CENTER)

rect(0, 84, W, 132, NAVY)
polygon([(619, 84), (900, 84), (900, 216), (590, 216)], WHITE)
polygon([(614, 84), (619, 84), (590, 216), (585, 216)], GREEN)
text('Presentación del proyecto Hephys', 44, 94, 545, 13, '#E4EFF9')
text("Sistema Web para la Gestión de<br/>Trámites Escolares en la Facultad<br/>de Estadística e Informática",
     44, 116, 545, 26, WHITE, True, max_height=99)
# Use the supplied artwork, trimming only its white perimeter.
with Image.open(assets / "HEPHYS.jpeg") as original:
    bbox = original.convert("L").point(lambda v: 255 if v < 180 else 0).getbbox()
    artwork = original.crop(bbox)
    c.drawImage(ImageReader(artwork), 639, H - 166, 216, 69, preserveAspectRatio=True)
text("Sistema de Trámites Escolares", 617, 177, 258, 15.5, NAVY, True, alignment=TA_CENTER)
rect(0, 216, W, 277 - 216, PALE)
for x, role, name in [
    (44, "ALUMNO", "José Ángel Guzmán Zavaleta"),
    (337, "DIRECTORA", "Mtra. Yaneth Reyes Estudillo"),
    (612, "CODIRECTORA", "Dra. Lorena Alonso Ramírez"),
]:
    text(role, x, 223, 248, 11.8, GREEN, True)
    text(name, x, 241, 250, 16.3, NAVY, True, max_height=23)

def section_header(title, top, glyph, base, foreground, accent):
    band_top = top - 5
    rect(0, band_top, W, 44, base)
    center = band_top + 22
    c.setFillColor(HexColor(accent))
    c.circle(58, H - center, 13, fill=1, stroke=0)
    title_x = 83
    aligned_label(title, glyph, 58, title_x, center, 21, 14, foreground, base)
    title_width = pdfmetrics.stringWidth(title, "SegoeBold", 21 * TYPE_SCALE)
    line(title_x + title_width + 16, center, 856, center, accent, 1)


SECTION_BG = "#F7F8F9"
rect(0, 277, W, 515 - 277, SECTION_BG)
section_header("Contexto del proyecto", 277, "building-columns", "#E3EDF5", NAVY, BLUE)
for x, label, glyph, accent, tint, copy in [
    (44, "Problema", "diagram-project", BLUE, "#E7F0F8", "Cuando una solicitud se atiende con varias herramientas, al estudiante le cuesta seguirla y al personal le resulta difícil reconstruir la decisión."),
    (457, "Objetivo", "bullseye", GREEN, "#E2F2E9", "Reunir la evidencia y el resultado del trámite en un expediente que el estudiante pueda consultar y el personal autorizado pueda revisar."),
]:
    c.setFillColor(HexColor(WHITE))
    c.roundRect(x, H - 412, 399, 94, 10, fill=1, stroke=0)
    c.setFillColor(HexColor(tint))
    c.roundRect(x + 12, H - 350, 27, 25, 7, fill=1, stroke=0)
    aligned_label(label, glyph, x + 25.5, x + 48, 337.5, 18, 14, accent, accent)
    line(x + 134, 337.5, x + 383, 337.5, tint, 1)
    text(copy, x + 18, 355, 363, 14.6, INK, max_height=54)
c.setFillColor(HexColor("#E4EDF4"))
c.roundRect(44, H - 474, 812, 54, 9, fill=1, stroke=0)
aligned_label("Evolución del prototipo", "code-branch", 64, 82, 447, 15.8, 17, NAVY, NAVY)
line(262, 430, 262, 464, "#B7CDDC", .9)
text("Hephys parte de un prototipo previo. Los dos módulos se integran de forma incremental y comparten el folio, los permisos y el historial de cada solicitud.",
     278, 428, 562, 14.4, INK, max_height=37)
text("<b>¿Por qué Hephys?</b> El nombre une Hefesto y system: una forja moderna para los trámites escolares.",
     44, 483, 812, 13.2, MUTED, max_height=34)

rect(0, 515, W, 814 - 515, NAVY)
section_header("Módulos a desarrollar en esta etapa", 515, "folder-open", NAVY, WHITE, "#91C8E8")
text("El prototipo permite revisar una evidencia de idioma o evaluar las materias de un expediente académico.",
     44, 562, 812, 14.3, WHITE, max_height=19)
for x, label, glyph, color, tint, items in [
    (44, "Acreditación del Idioma", "language", BLUE, "#EDF4FA", [
        ("Evidencia", "El estudiante adjunta su comprobante de inglés en PDF."),
        ("Revisión", "La secretaría asignada revisa el comprobante y registra su decisión."),
        ("Resultado", "El estudiante consulta la decisión. Si se aprueba, puede descargar la resolución."),
    ]),
    (457, "Equivalencia/Revalidación de EE", "book-open", GREEN, "#EFF7F2", [
        ("Evidencia", "El estudiante registra materias, créditos y experiencias educativas (EE) propuestas."),
        ("Revisión", "La coordinación evalúa cada materia y turna los casos procedentes a la Secretaría Académica."),
        ("Resultado", "El expediente conserva la evaluación de cada materia y la decisión final."),
    ]),
]:
    c.setFillColor(HexColor(WHITE))
    c.roundRect(x, H - 754, 399, 164, 10, fill=1, stroke=0)
    c.setFillColor(HexColor(color))
    c.roundRect(x + 12, H - 624, 28, 26, 7, fill=1, stroke=0)
    aligned_label(label, glyph, x + 26, x + 49, 611, 18, 15, color, WHITE)
    line(x + 13, 631, x + 386, 631, "#D6E4E3", .8)
    c.setFillColor(HexColor(tint))
    c.roundRect(x + 8, H - 749, 383, 37, 6, fill=1, stroke=0)
    line(x + 22, 646, x + 22, 729, "#B2C7CA", 1)
    for index, (step, copy) in enumerate(items):
        y = 638 + index * 39
        c.setFillColor(HexColor(color))
        c.circle(x + 22, H - y - 8, 4, stroke=0, fill=1)
        text(step, x + 33, y, 65, 13.4, color, True, max_height=17)
        text(copy, x + 105, y, 277, 13, INK, max_height=33)
line(44, 764, 856, 764, "#7192AF", .7)
text("<b>Otros trámites del catálogo.</b> Justificante médico, constancia de estudios, examen extraordinario y título de suficiencia, y altas o bajas de experiencias educativas.",
     44, 771, 812, 13.2, "#E9F1F8", max_height=33)
rect(0, 814, W, 1033 - 814, GREEN)
section_header("Metodología de desarrollo de Hephys", 814, "arrows-rotate", GREEN, WHITE, "#B1E5CB")

# Cada tarjeta usa un diagrama adecuado al método que describe.
for x, title, color in [
    (44, "PDCA · Ciclo de mejora continua", GREEN),
    (457, "Diseño centrado en el usuario (DCU)", BLUE),
]:
    c.setFillColor(HexColor(WHITE))
    c.roundRect(x, H - 1016, 399, 159, 10, fill=1, stroke=0)
    text(title, x + 18, 866, 363, 17.2, color, True, max_height=22)
    line(x + 15, 892, x + 384, 892, "#D6E4E3", .8)

# La flecha entre cada par de nodos indica el sentido de repetición.
cx, cy, radius = 109, 954, 36
c.setStrokeColor(HexColor(GREEN))
c.setLineWidth(1.8)
c.circle(cx, H - cy, radius, fill=0, stroke=1)
for angle in (-45, 45, 135, 225):
    a = radians(angle)
    x, y = cx + radius * cos(a), cy + radius * sin(a)
    tx, ty = -sin(a), cos(a)
    polygon([(x + 4*tx, y + 4*ty),
             (x - 3*tx + 3*cos(a), y - 3*ty + 3*sin(a)),
             (x - 3*tx - 3*cos(a), y - 3*ty - 3*sin(a))], GREEN)
for i, (letter, stage, action) in enumerate([
    ("P", "Planear", "Definir una meta y cómo medirla."),
    ("D", "Hacer", "Probar el cambio a pequeña escala."),
    ("C", "Verificar", "Comparar el resultado con la meta."),
    ("A", "Actuar", "Adoptar o ajustar el cambio y repetir el ciclo."),
]):
    a = radians(-90 + 90*i)
    x, y = cx + radius*cos(a), cy + radius*sin(a)
    c.setFillColor(HexColor(GREEN))
    c.circle(x, H - y, 9.5, fill=1, stroke=0)
    text(letter, x - 9, y - 7.8, 18, 13, WHITE, True, alignment=TA_CENTER)
    top = 896 + 29*i
    text(stage, 177, top, 250, 13.7, GREEN, True)
    text(action, 177, top + 15, 253, 12.8, INK, max_height=16)

line(655, 900, 655, 1006, "#DCE5ED", .7)
line(472, 953, 841, 953, "#DCE5ED", .7)
for i, (glyph, label, action) in enumerate([
    ("users", "Contexto", "Conocer a los usuarios, sus tareas y su entorno."),
    ("list-check", "Requisitos", "Precisar qué deben poder hacer en el portal."),
    ("pen-ruler", "Prototipo", "Diseñar una solución para esas tareas."),
    ("comments", "Evaluación", "Probarla con usuarios y refinar el diseño."),
]):
    row, col = divmod(i, 2)
    x, top = 473 + 194*col, 900 + 57*row
    aligned_label(label, glyph, x + 7, x + 21, top + 9, 14.2, 12.5, BLUE, BLUE)
    text(action, x, top + 21, 174, 13, INK, max_height=32)


rect(0, 1033, W, 163, SECTION_BG)
section_header("Arquitectura técnica y seguridad", 1033, "lock", "#384F65", WHITE, "#B8D0E0")
for y, label, copy in [
    (1080, "Python", "Valida la estructura del PDF y los créditos y calificaciones de las materias."),
    (1117, "Django", "Comprueba el rol y el acceso al expediente antes de mostrar archivos o registrar una decisión."),
    (1154, "MySQL", "Relaciona folios, materias y decisiones. Una transacción guarda el expediente completo."),
]:
    label_height = text(label, 74, y, 57, 14, BLUE, True)
    logo_size = 22
    c.drawImage(str(assets / f"logo-{label.lower()}.png"),
                44, H - y - (label_height + logo_size) / 2,
                logo_size, logo_size, mask="auto")
    text(copy, 138, y, 368, 13.1, INK, max_height=33)
polygon([(518, 1080), (856, 1080), (856, 1169), (837, 1187),
         (518, 1187)], "#DBE4EB")
text("Protección del expediente", 533, 1088, 308, 16, NAVY, True)
text("Al descargar un archivo se comprueba su integridad. La bitácora registra quién cambió el estado de una solicitud y cuándo.",
     533, 1118, 308, 14, INK, max_height=54)
rect(0, 1196, W, 4, GREEN)

c.showPage()
c.save()

reader = PdfReader(PDF)
assert len(reader.pages) == 1
box = reader.pages[0].mediabox
assert abs(float(box.width) / cm - 90) < .01 and abs(float(box.height) / cm - 120) < .01
content = " ".join(reader.pages[0].extract_text().split())
for expected in [TITLE, "Sistema de Trámites Escolares", "Dra. Lorena Alonso Ramírez",
                 "Mtra. Yaneth Reyes Estudillo", "José Ángel Guzmán Zavaleta", "Acreditación del Idioma",
                 "Equivalencia/Revalidación de EE", "PDCA", "(DCU)", "Python", "Django", "MySQL", "moderna"]:
    assert expected in content, expected
for obsolete in ["FEI", "Traspaso", "morderna", "¿Cómo se atiende tu solicitud?"]:
    assert obsolete not in content, obsolete
with pdfium.PdfDocument(str(PDF)) as doc:
    doc[0].render(scale=1500 / float(box.width)).to_pil().save(PREVIEW)
print("Cartel de 90 x 120 cm verificado.")
