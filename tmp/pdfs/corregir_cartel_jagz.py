"""Actualiza el cartel entregado por el autor y conserva sus ilustraciones y tipografía."""
from io import BytesIO
from pathlib import Path
import re
import sys

import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject
from reportlab.lib.units import cm
from reportlab.pdfgen.canvas import Canvas


source = Path(sys.argv[1])
assets = Path(__file__).resolve().parent
dest = assets.parents[1] / "output/pdf/HEPHYS - JAGZ corregido.pdf"
reader = PdfReader(source)
writer = PdfWriter()
page = writer.add_page(reader.pages[0])
stream = page.get_contents().get_data().decode("ascii")
fonts = page["/Resources"]["/Font"]


def revise(marker, copy, width=820, max_lines=1, heading=False, leading=None, font_size=None):
    """Reemplaza un bloque de texto en su posición, con la fuente incrustada."""
    global stream
    matches = [line for line in stream.splitlines() if line.startswith("BT ") and marker in line]
    assert len(matches) == 1, marker
    old = matches[0]
    prefix = old[:old.index("(")]
    if font_size is not None:
        prefix = re.sub(r"[\d.]+ Tf", f"{font_size} Tf", prefix)
    if leading is not None:
        prefix = re.sub(r"[\d.]+ TL", f"{leading} TL", prefix)
    if heading:
        prefix = prefix.replace("52 756 Tm", "52 754 Tm").replace("12.6 Tf", "17 Tf")
    name, size = re.search(r"(/\S+) ([\d.]+) Tf", prefix).groups()
    font = fonts[name]
    mapping = font["/ToUnicode"].get_data().split(b"beginbfchar")[1].split(b"endbfchar")[0]
    codes = {chr(int(target, 16)): int(code, 16)
             for code, target in re.findall(rb"<(..)> <(....)>", mapping)}

    def measure(line):
        return sum(float(font["/Widths"][codes[ch] - font["/FirstChar"]]) for ch in line) * float(size) / 1000

    lines = []
    for word in copy.split():
        if lines and measure(lines[-1] + " " + word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    assert len(lines) <= max_lines, (marker, lines)
    encoded = ["<" + bytes(codes[ch] for ch in line).hex() + "> Tj" for line in lines]
    stream = stream.replace(old, prefix + " T* ".join(encoded) + " ET" if lines else "")


problem = ("La revisión manual retrasa la acreditación de idioma y la equivalencia/revalidación de EE. "
           "La información dispersa propicia errores y dificulta seguir cada solicitud y entender la decisión final.")
objective = ("Desarrollar y probar dos módulos de HEPHYS para que el estudiante pueda ver cómo va su "
             "solicitud y el personal autorizado pueda revisar los documentos y responder en un solo lugar.")
revise("(Si los documentos", problem, 391, 4, leading=18, font_size=14.2)
revise("(Desarrollar y probar", objective, 399, 5, leading=18, font_size=14.2)
# Bajar 5 mm los dos párrafos dentro de sus columnas.
for column_x in (40, 461):
    origin = f"1 0 0 1 {column_x} 790.4 cm"
    assert stream.count(origin) == 1
    stream = stream.replace(origin, f"1 0 0 1 {column_x} 785.4 cm")
revise(r"(Evoluci\001n)", "Evolución de Hephys", heading=True)
revise(r"(Los dos m\003dulos", "")
revise("QUE YA INCLUYE EL PROTOTIPO", "")
idioma = ("El estudiante enviará su comprobante en PDF y podrá consultar en línea si sigue en revisión. "
          "Cuando Secretaría Académica apruebe la solicitud, podrá descargar la resolución.")
equivalencia = ("El personal evaluará las materias cursadas y sus créditos. El estudiante podrá seguir "
                "la revisión en el portal y consultar qué experiencias educativas (EE) se le reconocen.")
revise(r"(El estudiante podr\002 subir", idioma, 368, 4)
revise(r"(El personal podr\002 revisar", equivalencia, 368, 4)
revise("se desarrolla y mejora", "Metodología")
revise("(Estudiantes y personal", "El ciclo de mejora continua (PDCA) integra el diseño centrado en el usuario (DCU) en el desarrollo de ambos módulos.")
revise("(Planear)", "Planear (contexto y requisitos)", 274)
revise("(Elegir con los usuarios", "Conocer las tareas de estudiantes y personal y acordar qué necesitan del portal para realizarlas.", 294, 2)
revise("(Hacer)", "Hacer (prototipos)", 283)
revise(r"(Dise\005ar y probar", "Crear prototipos para presentar y revisar solicitudes según los requisitos acordados.", 309, 3)
revise("(Verificar)", "Verificar (evaluación con usuarios)", 274)
revise("(Observar si terminan", "Observar a los usuarios realizar esas tareas y contrastar los resultados con los requisitos.", 294, 3)
revise("(Actuar)", "Actuar (mejora del prototipo)", 283)
revise("(Corregir lo que", "Incorporar las mejoras y retomar los requisitos o el diseño que deban revisarse en el siguiente ciclo.", 309, 3)
python_description = "Comprueba que el archivo sea un PDF válido, revisa los créditos y las calificaciones de cada materia."
revise("(Comprueba que el archivo", python_description, 257, 3)
revise("(Relaciona cada folio", "Es la base de datos del portal. Almacena y organiza la información de las solicitudes para su consulta y seguimiento.", 257, 3)
footer_start = stream.index(".890196 .960784 .929412 rg\nn\n0 0 m", stream.index("(MySQL)"))
stream = stream[:footer_start]

# Mover la franja y el grupo de cuatro trámites en el espacio del cartel (mm).
band_start = stream.index(".917647 .952941 .960784 rg\nn\n44 746 m")
icons_start = stream.index("q\n.86 0 0 .86 52 702 cm", band_start)
modules_start = stream.index("q\nBT 1 0 0 1 40 650 Tm", icons_start)
method_start = stream.index(".94902 .972549 .964706 rg\nn\n0 197 m", modules_start)
section_shift = 38
stream = (stream[:band_start].replace("446 783 l S", "446 750 l S")
          + f"q\n1 0 0 1 0 -{section_shift} cm\n"
          + "q\n1 0 0 1 0 -6 cm\n"
          + "q\n1 0 0 1 0 -6 cm\n" + stream[band_start:icons_start]
          + "Q\nq\n1 0 0 1 0 8 cm\n" + stream[icons_start:modules_start] + "Q\n"
          + stream[modules_start:method_start] + "Q\n" + stream[method_start:] + "Q\n")

replacement = DecodedStreamObject()
replacement.set_data(stream.encode("ascii"))
page.replace_contents(replacement)

# Sustituir los pictogramas genéricos por las marcas de las tres tecnologías.
overlay = BytesIO()
c = Canvas(overlay, pagesize=(90 * cm, 120 * cm))
c.scale(cm / 10, cm / 10)
c.translate(0, -section_shift)
for i, tech in enumerate(("python", "django", "mysql")):
    x = 39 + 280 * i
    c.setFillColorRGB(1, 1, 1)
    c.rect(x, 118, 30, 30, fill=1, stroke=0)
    c.drawImage(str(assets / f"logo-{tech}.png"), x + 2, 120, 26, 26, mask="auto")
c.save()
page.merge_page(PdfReader(overlay).pages[0])
writer.add_metadata({"/Title": reader.metadata.title, "/Author": reader.metadata.author})
writer.write(dest)
final = PdfReader(dest)
assert len(final.pages) == 1 and final.pages[0].mediabox == page.mediabox
content = " ".join(final.pages[0].extract_text().split())
for term in (problem, objective, idioma, equivalencia, python_description, "Evolución de Hephys", "Metodología", "Planear", "Hacer", "Verificar", "Actuar",
             "Módulos a desarrollar en esta etapa", "Revalidación de EE"):
    assert term in content, term
assert "Seguridad en ambos módulos" not in content and "Cómo se protege el expediente" not in content
with pdfium.PdfDocument(str(dest)) as pdf:
    pdf[0].render(scale=1500 / float(page.mediabox.width)).to_pil().save(dest.with_suffix(".png"))
