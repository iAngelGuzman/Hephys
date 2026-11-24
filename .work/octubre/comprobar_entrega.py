import json, hashlib, shutil, zipfile
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
from xml.etree import ElementTree as ET
from openpyxl import load_workbook

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
OUT=ROOT/'outputs/reporte-octubre-2026'
d=json.loads((BASE/'analisis.json').read_text(encoding='utf-8'))
source=Path(r'C:\Users\JoseANG3L\Downloads\xavq6Elk - hephys(3).json')
cutoff='2026-11-01T06:00:00.000Z'
state={}
due={}
first={}
for a in sorted(d['raw']['actions'],key=lambda x:(x['date'],x['id'])):
    if a['date']>=cutoff: break
    c=a['data'].get('card',{})
    cid=c.get('id')
    if a['type']=='createCard':
        state[cid]=a['data']['list']['id']
        due[cid]=c.get('due')
    if a['type']=='updateCard' and 'due' in a['data'].get('old',{}): due[cid]=c.get('due')
    if 'listAfter' in a['data']:
        state[cid]=a['data']['listAfter']['id']
        if a['data']['listAfter']['name']=='Terminados' and a['date']>='2026-10-01T06:00:00.000Z':
            first.setdefault(cid,(a['date'],due[cid]))
lists={l['id']:l['name'] for l in d['raw']['lists']}
for r in d['rows']:
    assert lists[state[r['id']]]==r['list'],r['code']
    if r['firstDone']:
        date,due_at_done=first[r['id']]
        assert datetime.fromisoformat(date.replace('Z','+00:00'))==datetime.fromisoformat(r['firstDone'])
        assert datetime.fromisoformat(due_at_done.replace('Z','+00:00'))==datetime.fromisoformat(r['dueAtDone'])
book=OUT/'HEPHYS_Analisis_Octubre_2026.xlsx'
wb=load_workbook(book,data_only=True)
assert wb.sheetnames==['Resumen','Corte octubre','Tarjetas JSON','Acciones JSON','Checklists JSON']
assert [wb['Resumen'][f'B{i}'].value for i in range(7,19)]==[6,10,5,0,6,0,1,2,3,10,0,3]
assert [wb['Resumen'][f'B{i}'].value for i in range(22,26)]==[5,3,20,28]
assert {wb['Tarjetas JSON'][f'A{i}'].value for i in range(6,50)}=={c['id'] for c in d['raw']['cards']}
assert {wb['Acciones JSON'][f'A{i}'].value for i in range(6,572)}=={a['id'] for a in d['raw']['actions']}
assert sum(wb['Acciones JSON'][f'E{i}'].value=='Octubre' for i in range(6,572))==302
assert sum(wb['Acciones JSON'][f'E{i}'].value=='Posterior' for i in range(6,572))==50
assert sum(bool(wb['Checklists JSON'][f'E{i}'].value) for i in range(6,132))==126
assert (wb['Acciones JSON']['C6'].value-wb['Acciones JSON']['D6'].value).total_seconds()==21600
fwb=load_workbook(book,data_only=False)
assert len(fwb['Resumen']._charts)==1
assert fwb['Corte octubre']['N6'].data_type=='f'
deck=OUT/'HEPHYS_Resultados_Octubre_2026_Entrega.pptx'
with zipfile.ZipFile(deck) as z:
    slides=[n for n in z.namelist() if __import__('re').fullmatch(r'ppt/slides/slide\d+\.xml',n)]
    assert len(slides)==9
    ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
    assert len(ET.fromstring(z.read('ppt/slides/slide7.xml')).findall('.//p:pic',ns))==1
    chart=next(n for n in z.namelist() if n.endswith('chart1.xml'))
    data=ET.fromstring(z.read(chart))
    vals=[float(n.text) for n in data.findall('.//c:val/c:numRef/c:numCache/c:pt/c:v',ns)]
    assert vals==[5,3,20],vals
    assert any(n.startswith('ppt/embeddings/') and n.endswith('.xlsx') for n in z.namelist())
sha=hashlib.sha256(source.read_bytes()).hexdigest()
assert sha==d['summary']['sourceSha256']
shutil.copyfile(source,OUT/'HEPHYS_Exportacion_2026-11-10.json')
readme='''HEPHYS - REPORTE DE OCTUBRE DE 2026
Presentado por José Ángel Guzmán Zavaleta

Archivos de entrega
- HEPHYS_Resultados_Octubre_2026_Entrega.pptx: presentación editable de 9 diapositivas.
- HEPHYS_Analisis_Octubre_2026.xlsx: Excel utilizado, con cálculos y datos tabulados.
- HEPHYS_Exportacion_2026-11-10.json: copia exacta de la exportación aportada.

Periodo: del 1 de octubre de 2026 a las 00:00 al 1 de noviembre a las 00:00,
con límite final exclusivo. Hora del centro de México, UTC-6.
Los cambios posteriores al corte se revierten a partir de actions[].

Universo de la gráfica: 28 tarjetas HEP. Se conservan las 44 tarjetas del JSON
en el Excel, incluidas 16 tarjetas informativas, separadores y actividades
heredadas sin código HEP. El plan completo incluye vencimientos de otros meses.

Resultados: 5 terminadas, 1 en Proceso, 2 en Revisión y 20 pendientes.
La gráfica de tres categorías agrupa Proceso y Revisión: 5 / 3 / 20.
No existe una lista Testing. WIP estricto 1; al añadir revisión, 3.
Velocidad: 6 tarjetas únicas entraron a Terminados mediante 10 movimientos.
HEP-04 volvió a revisión, por eso permanecían 5 terminadas al corte.
Cumplimiento registrado: 0 de 6 entradas a tiempo. La fecha comparada es el due
vigente en la primera entrada a Terminados del mes, no el due actual.
Las 5 conservadas en Terminados también registran retraso.

El historial prueba movimientos registrados, no fechas reales de entrega.
Las causas de los atrasos no constan en comentarios de octubre. El reporte
distingue los hechos medibles de las hipótesis tomadas del PDF de septiembre.
Hay 10 altas HEP y 0 nuevas tarjetas con etiquetas observadas de urgencia o
cambio de requerimiento. Sin línea base aprobada no se puede afirmar que las
10 altas fueran trabajo no planificado. Las etiquetas corresponden a la foto
de exportación y no prueban todas sus altas o bajas históricas.

El Excel tiene cinco hojas: Resumen, Corte octubre, Tarjetas JSON,
Acciones JSON y Checklists JSON. Conserva 566 acciones, 36 listas de
verificación y 126 ítems. El resumen y los cálculos del corte usan fórmulas.
Los campos extensos de descripción y JSON conservan su texto completo.
Para un nuevo corte hay que reprocesar el historial de la nueva exportación.

El plan de noviembre es una propuesta fechada el 10/11/2026. No presenta los
avances de noviembre como resultados de octubre ni modifica el tablero.

SHA-256 del JSON original:
'''+sha+'\n'
(OUT/'LEEME.txt').write_text(readme,encoding='utf-8')
package=OUT/'HEPHYS_Entrega_Octubre_2026.zip'
with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in (deck,book,OUT/'HEPHYS_Exportacion_2026-11-10.json',OUT/'LEEME.txt'):
        z.write(p,p.name)
with zipfile.ZipFile(package) as z: assert z.testzip() is None
(BASE/'comprobacion-entrega.json').write_text(json.dumps({'forwardAndReverseAgree':True,'sourceSha256':sha,'workbookCellsCorrect':True,'slideCount':9,'nativePieValues':vals,'packageFiles':zipfile.ZipFile(package).namelist()},indent=2),encoding='utf-8')
print('Comprobación independiente del historial, Excel, PPTX y ZIP: correcta.')
print(package)
