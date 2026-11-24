from pathlib import Path
from PIL import Image
import pypdfium2 as pdfium
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

assets = Path(__file__).resolve().parent
dest = assets.parents[1] / 'output/pdf/cartel-hephys-editorial-90x120.pdf'
title = 'Sistema Web para la Gestión de Trámites Escolares en la Facultad de Estadística e Informática'
navy, blue, green = '#0B2C48', '#105BA8', '#087852'
mint, white, ink, muted = '#9FE3C6', '#FFFFFF', '#19394B', '#435D6B'
for name, font in [('Body', 'segoeui'), ('Bold', 'segoeuib'), ('Serif', 'georgia')]:
    pdfmetrics.registerFont(TTFont(name, 'C:/Windows/Fonts/' + font + '.ttf'))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold')
c = Canvas(str(dest), pagesize=(90*cm, 120*cm))
c.setTitle(title)
c.setAuthor('José Ángel Guzmán Zavaleta')
c.scale(cm/10, cm/10)
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,1200-y-h,w,h,fill=1,stroke=0)
def rule(x,y,w,color):
    box(x,y,w,0.85,color)
def txt(s,x,y,w,h,size,face='Body',color=ink,spacing=1.25):
    style = ParagraphStyle('print',fontName=face,fontSize=size,leading=size*spacing,textColor=HexColor(color))
    p = Paragraph(s,style)
    _,height = p.wrap(w,1200)
    assert height <= h+.01, (s, height, h)
    p.drawOn(c,x,1200-y-height)
def shape(points, color):
    p=c.beginPath()
    for i,(x,y) in enumerate(points):
        (p.moveTo if i==0 else p.lineTo)(x,1200-y)
    p.close()
    c.setFillColor(HexColor(color))
    c.drawPath(p,fill=1,stroke=0)
def logo(file,x,y,w,h,crop=False):
    with Image.open(assets/file) as img:
        if crop:
            img=img.crop(img.convert('L').point(lambda v: 255 if v<180 else 0).getbbox())
        c.drawImage(ImageReader(img),x,1200-y-h,w,h,mask='auto',preserveAspectRatio=True,anchor='c')

box(0,0,900,1200,white)
box(0,0,900,6,green)
logo('HEPHYS.jpeg',42,24,160,50,True)
txt('Sistema de Trámites Escolares',40,80,173,17,11,'Bold',navy)
txt('Universidad Veracruzana',337,32,344,29,20,'Bold',navy)
txt('Facultad de Estadística e Informática',337,62,360,20,13,'Body',muted)
logo('logo-uv-con-nombre.png',701,20,63,74)
logo('logo-fei-con-nombre.png',788,19,66,74)
rule(40,109,820,'#CFDCD9')

txt('Sistema Web para la Gestión<br/>de Trámites Escolares en la<br/>Facultad de Estadística<br/>e Informática',40,132,587,169,37,'Serif',navy,1.09)
# Illustration of an academic record and the controls that protect it.
box(660,128,200,178,'#E5F2EF')
shape([(660,306),(860,162),(860,306)],'#C9E7DC')
shape([(688,160),(784,154),(793,272),(697,278)],blue)
shape([(708,145),(779,145),(801,167),(801,263),(708,263)],white)
shape([(779,145),(801,167),(779,167)],'#AECFDC')
for y,length in [(174,45),(185,59),(195,50),(213,34),(223,46)]:
    box(719,y,length,2.3,'#81A7BC')
shape([(764,216),(791,207),(818,216),(815,242),(808,255),(791,268),(775,256),(766,240)],green)
shape([(775,236),(780,231),(788,239),(804,221),(809,226),(788,250)],white)

for x,role,name in [(40,'ALUMNO','José Ángel Guzmán Zavaleta'),(327,'DIRECTORA','Mtra. Yaneth Reyes Estudillo'),(607,'CODIRECTORA','Dra. Lorena Alonso Ramírez')]:
    txt(role,x,328,240,17,10.7,'Bold',green)
    txt(name,x,345,247,24,14.7,'Bold',navy)
rule(40,379,820,'#CFDCD9')
for x, label, copy in [
    (40,'El problema','Cuando un trámite se atiende en varias herramientas, al estudiante le cuesta seguir su solicitud y al personal le resulta difícil reconstruir la decisión.'),
    (458,'El objetivo','Reunir la evidencia, la revisión y el dictamen en un expediente que el estudiante pueda consultar y que solo el personal autorizado pueda resolver.')]:
    txt(label,x,395,395,29,20,'Serif',navy)
    txt(copy,x,429,395,62,14.1)

box(0,496,900,334,navy)
box(0,496,900,4,green)
txt('Módulos a desarrollar en esta etapa',40,516,820,42,28,'Serif',white)
txt('Hephys parte de un prototipo previo. Cada módulo se integra de forma incremental y aprovecha el folio, los permisos y el historial que comparten los trámites.',40,566,820,42,14.3,'Body','#D3E5EC')
for x,head,details in [
    (40,'Acreditación del Idioma',[('Solicitud','El estudiante adjunta su comprobante de inglés en PDF.'),('Revisión','La secretaría asignada revisa el documento y registra su decisión.'),('Resultado','El estudiante consulta el dictamen de acreditación.')]),
    (460,'Equivalencia/Revalidación de EE',[('Solicitud','El estudiante registra materias, créditos y experiencias educativas (EE) propuestas.'),('Revisión','La coordinación evalúa cada materia y turna los casos procedentes a la Secretaría Académica.'),('Resultado','El expediente conserva el dictamen con el detalle por materia.')])]:
    rule(x,619,392,'#58808C')
    txt(head,x,633,400,29,20,'Bold',white)
    for j,(label,copy) in enumerate(details):
        y=677+48*j
        txt(label,x,y,79,24,13.1,'Bold',mint)
        txt(copy,x+81,y,311,43,13.4,'Body',white)
txt('<b>Otros trámites del catálogo.</b> Justificante médico, constancia de estudios, examen extraordinario y título de suficiencia, y altas o bajas de experiencias educativas.',40,844,820,36,13,'Body',muted)
rule(40,888,820,'#CFDCD9')

txt('Desarrollo del portal',40,906,390,36,23,'Serif',navy)
txt('PDCA organiza cada entrega. El diseño centrado en el usuario (DCU) guía el trabajo con estudiantes y personal.',40,949,384,51,13.3)
for j,(label,copy) in enumerate([
    ('Planear','Identificar qué necesita cada usuario.'),
    ('Hacer','Prototipar el formulario e integrar la función.'),
    ('Verificar','Observar su uso y probar los permisos.'),
    ('Actuar','Ajustar la interfaz y priorizar la siguiente entrega.')]):
    y=1010+32*j
    txt(label,40,y,72,22,13.5,'Bold',green)
    txt(copy,114,y,315,30,12.9)
box(441,912,.8,224,'#CCDAD7')
txt('Arquitectura y seguridad',458,906,403,36,23,'Serif',navy)
for y,label,copy in [
    (951,'Python','Valida el comprobante en PDF y los datos académicos de las materias.'),
    (1005,'Django','Gestiona formularios y comprueba quién puede revisar el expediente o descargar sus archivos.'),
    (1060,'MySQL','Relaciona folios, materias y decisiones. Las transacciones evitan que un registro quede incompleto.')]:
    txt(label,458,y,70,22,14,'Bold',blue)
    txt(copy,535,y,323,51,13.3)
box(0,1150,900,50,'#E5F2EF')
txt('Seguridad del expediente',40,1164,216,23,15,'Bold',green)
txt('Se verifica la integridad de los archivos y se registra quién cambió cada estado y cuándo.',270,1164,593,33,13.2)
box(0,1196,900,4,green)
c.showPage()
c.save()
r = PdfReader(dest)
page = r.pages[0]
assert len(r.pages)==1 and all(abs(a-b)<0.02 for a,b in zip((float(page.mediabox.width)/cm,float(page.mediabox.height)/cm),(90,120)))
content=' '.join(page.extract_text().split())
for required in (title, 'Sistema de Trámites Escolares','Dra. Lorena Alonso Ramírez','Acreditación del Idioma','Equivalencia/Revalidación de EE','PDCA','DCU','MySQL'):
    assert required in content, required
with pdfium.PdfDocument(str(dest)) as pdf:
    pdf[0].render(scale=1350/float(page.mediabox.width)).to_pil().save(dest.with_suffix('.png'))

