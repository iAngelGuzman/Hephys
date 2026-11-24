from pathlib import Path
from openpyxl import load_workbook
from xml.etree import ElementTree as ET
import json, hashlib, shutil, zipfile

base=Path(__file__).resolve().parent
out=base.parents[1]/'outputs/reporte-octubre-2026-simulado'
book=out/'HEPHYS_Analisis_Octubre_2026_Simulado.xlsx'
deck=out/'HEPHYS_Resultados_Octubre_2026_Simulado.pptx'
wb=load_workbook(book,data_only=True)
assert len(wb.sheetnames)==6
assert wb['Resumen']['B10'].value==5
assert wb['Resumen']['B11'].value==1
assert abs(wb['Resumen']['B12'].value-5/6)<1e-12
ass=wb['Supuestos simulados']
assert [ass[f'E{i}'].value for i in range(6,12)]==['A tiempo']*5+['Retraso']
assert ass['F11'].value==3
assert all(wb['Corte octubre'][f'N{i}'].value=='Retraso' for i in [6,7,8,9,10,11])
original=load_workbook(base.parents[1]/'outputs/reporte-octubre-2026/HEPHYS_Analisis_Octubre_2026.xlsx',data_only=True)
assert original['Resumen']['B12'].value==0
assert wb['Resumen']['B9'].value==original['Resumen']['B9'].value==5
assert wb['Tarjetas JSON']['A3'].value==original['Tarjetas JSON']['A3'].value
with zipfile.ZipFile(deck) as z:
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
    for i in range(1,10):
        txt=' '.join(n.text or '' for n in ET.fromstring(z.read(f'ppt/slides/slide{i}.xml')).findall('.//a:t',ns))
        assert 'ESCENARIO SIMULADO' in txt,(i,txt)
        if i==3: assert '83,3' in txt and '16,7' in txt
    chart=next(n for n in z.namelist() if n.endswith('chart1.xml'))
    vals=[float(n.text) for n in ET.fromstring(z.read(chart)).findall('.//c:val/c:numRef/c:numCache/c:pt/c:v',ns)]
    assert vals==[5,3,20]
source=Path(r'C:\Users\JoseANG3L\Downloads\xavq6Elk - hephys(3).json')
expected=json.loads((base/'analisis.json').read_text(encoding='utf-8'))['summary']['sourceSha256']
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
copy=out/'HEPHYS_Exportacion_Original_2026-11-10.json'
shutil.copyfile(source,copy)
readme='''ESCENARIO SIMULADO - HEPHYS OCTUBRE DE 2026

Versión de ejemplo solicitada por el usuario. Las fechas de entrega son
hipotéticas y NO constituyen evidencia de entregas reales.

Resultado del ejemplo: 5 de 6 tarjetas a tiempo (83,3 %) y 1 con retraso
(16,7 %). HEP-06 tiene entrega hipotética el 19/10/2026 a las 07:55, tres
días después de su vencimiento del 16/10/2026 a las 07:55.

La población son las 6 tarjetas registradas con entrada a Terminados en
octubre. Cuatro fechas hipotéticas de entrega son anteriores a octubre:
HEP-01 20/08/2026, HEP-02 03/09/2026, HEP-03 13/09/2026, HEP-04 25/09/2026.
HEP-05 tiene entrega hipotética el 01/10/2026.
La tasa mide cumplimiento de esa cohorte de registro, no solo entregas
fechadas en octubre. Se conservan sus vencimientos originales históricos.

El estado al corte proviene del JSON: 5 terminadas, 1 en Proceso, 2 en
Revisión y 20 pendientes. Una de las 6 tarjetas registradas como Done
volvió a revisión. La gráfica agrupa Proceso y Revisión: 5 / 3 / 20.

La causa de retraso propuesta para HEP-06 es un supuesto de ejemplo.
La presentación identifica el escenario simulado en todas las páginas.
El Excel contiene los supuestos editables en amarillo y conserva el
historial original en Corte octubre, Tarjetas JSON y Acciones JSON.

La exportación JSON se incluye sin cambios. La versión anterior del reporte
con los resultados registrados en Trello se conserva por separado.
'''
(out/'LEEME_SIMULADO.txt').write_text(readme,encoding='utf-8')
bundle=out/'HEPHYS_Entrega_Octubre_2026_Simulado.zip'
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in [deck,book,copy,out/'LEEME_SIMULADO.txt']:z.write(p,p.name)
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
(base/'comprobacion-simulado.json').write_text(json.dumps({'onTime':5,'late':1,'rate':5/6,'lateDays':3,'sourceUnchanged':True,'originalReportRate':0,'scenarioLabelOnAllSlides':True,'package':str(bundle)},indent=2),encoding='utf-8')
print('Escenario simulado verificado: 5 a tiempo, 1 con 3 días de retraso. Originales conservados.')
