import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';
const here=path.dirname(fileURLToPath(import.meta.url));
const base=path.resolve(here,'..');
const sim=process.argv.includes('--simulado');
const output=path.resolve(here,'../../../outputs/'+(sim?'reporte-octubre-2026-simulado':'reporte-octubre-2026'));
const bookName=sim?'HEPHYS_Analisis_Octubre_2026_Simulado.xlsx':'HEPHYS_Analisis_Octubre_2026.xlsx';
const d=JSON.parse(await fs.readFile(path.join(base,'analisis.json'),'utf8'));
const wb=Workbook.create();
const names=sim?['Resumen','Supuestos simulados','Corte octubre','Tarjetas JSON','Acciones JSON','Checklists JSON']:['Resumen','Corte octubre','Tarjetas JSON','Acciones JSON','Checklists JSON'];
names.forEach(n=>wb.worksheets.add(n));
const [summary,cut,raw,acts,checks]=['Resumen','Corte octubre','Tarjetas JSON','Acciones JSON','Checklists JSON'].map(n=>wb.worksheets.getItem(n));
const blue='#153D6B', ink='#172E49', grey='#60748C', light='#EDF3F8';
const wall=v=>v?new Date(v.slice(0,19)+'Z'):null;
const local=v=>v?new Date(new Date(v).getTime()-6*3600000):null;
const safe=v=>typeof v==='string'&&/^[=+@]/.test(v)?"'"+v:v;
const compact=v=>JSON.stringify(v);
function setup(sh,cols,rows){
 sh.showGridLines=false;
 sh.getRangeByIndexes(0,0,rows,cols).format.font={name:'Arial',size:11,color:ink};
 sh.getRangeByIndexes(0,0,rows,cols).format.rowHeight=21;
 sh.getRangeByIndexes(0,0,rows,cols).format.verticalAlignment='center';
}
function table(sh,headers,values,name,widths){
 const n=values.length+5;
 setup(sh,headers.length,n);
 sh.getRange('A1').values=[[sh.name]];
 sh.getRange('A1').format.font={size:16,bold:true,color:blue};
 sh.getRangeByIndexes(4,0,1,headers.length).values=[headers];
 sh.getRangeByIndexes(5,0,values.length,headers.length).values=values.map(r=>r.map(safe));
 const end=sh.getRangeByIndexes(4,0,values.length+1,headers.length);
 sh.tables.add(end.address??`A5:${col(headers.length-1)}${n}`,true,name);
 sh.getRangeByIndexes(4,0,1,headers.length).format={fill:blue,font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},rowHeight:40,wrapText:true,horizontalAlignment:'center'};
 widths.forEach((w,i)=>sh.getRangeByIndexes(0,i,n,1).format.columnWidth=w);
 sh.freezePanes.freezeRows(5);
 sh.freezePanes.freezeColumns(1);
 return n;
}
function col(n){let s='';for(n++;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s;}
setup(summary,13,55);summary.tabColor=blue;
summary.getRange('A1').values=[[sim?'HEPHYS · Octubre de 2026 · ESCENARIO SIMULADO':'HEPHYS · Resultados de octubre de 2026']];
summary.getRange('A1').format.font={name:'Arial',size:17,bold:true,color:blue};
summary.getRange('A3:B4').values=[['Inicio local',new Date('2026-10-01T00:00:00Z')],['Fin exclusivo local',new Date('2026-11-01T00:00:00Z')]];
summary.getRange('B3:B4').setNumberFormat('dd/mm/yyyy hh:mm');
summary.getRange('A:A').format.columnWidth=41;
summary.getRange('B:B').format.columnWidth=22;
summary.getRange('C:C').format.columnWidth=18;
summary.getRange('D:D').format.columnWidth=3;
summary.getRange('E:M').format.columnWidth=11;
summary.getRange('A6:B6').values=[['Métrica','Resultado']];
summary.getRange('A6:B6').format={fill:blue,font:{bold:true,color:'#FFFFFF'}};
const cr=d.rows.map(r=>[r.code,r.name,r.list,null,wall(r.created),wall(r.start),wall(r.due),wall(r.firstDone),wall(r.dueAtDone),d.doneMoves.filter(m=>m.cardId===r.id).length,wall(r.entered),null,null,null,null,null,null,null,null,null,r.labels,null,r.url]);
const cutEnd=table(cut,['HEP','Nombre al corte','Lista al corte','Grupo gráfica','Creada local','Inicio al corte','Vence al corte','Primera entrada Done octubre','Vence al entrar Done','Movimientos Done octubre','Entrada en lista al corte','Días en lista','Entró Done octubre','Cumplimiento registrado','Retraso entrada Done (días)','Vencida sin cierre','Días vencida','WIP estricto','En Revisión','Alta en octubre','Etiquetas exportación','Etiqueta urgencia/cambio','URL'],cr,'CorteOctubre',[13,58,21,20,22,22,22,22,22,18,22,16,17,23,22,16,16,16,16,16,48,22,42]);
cut.getRange('A2').values=[['Estado reconstruido al 31/10/2026. Hora del centro de México (UTC-6). En Proceso en la gráfica incluye En Revisión.']];
cut.getRange('A3').values=[['Etiquetas: foto de la exportación. El JSON no permite demostrar todas sus altas/bajas históricas.']];
cut.getRange(`B6:B${cutEnd}`).format.wrapText=true;
cut.getRange(`A6:W${cutEnd}`).format.rowHeight=48;
for(let i=6;i<=cutEnd;i++){
 const f={D:`=IF(C${i}="Terminados","Terminadas",IF(OR(C${i}="En Proceso",C${i}="En Revisión",C${i}="Testing"),"En Proceso","Pendientes"))`,L:`='Resumen'!$B$4-K${i}`,M:`=IF(ISNUMBER(H${i}),1,0)`,N:`=IF(M${i}=0,"n.a.",IF(ISNUMBER(I${i}),IF(H${i}<=I${i},"A tiempo","Retraso"),"Sin fecha"))`,O:`=IF(M${i}=0,"n.a.",IF(ISNUMBER(I${i}),MAX(0,H${i}-I${i}),"Sin fecha"))`,P:`=IF(AND(C${i}<>"Terminados",ISNUMBER(G${i}),G${i}<'Resumen'!$B$4),1,0)`,Q:`=IF(P${i}=1,'Resumen'!$B$4-G${i},0)`,R:`=IF(OR(C${i}="En Proceso",C${i}="Testing"),1,0)`,S:`=IF(C${i}="En Revisión",1,0)`,T:`=IF(AND(E${i}>='Resumen'!$B$3,E${i}<'Resumen'!$B$4),1,0)`,V:`=IF(OR(ISNUMBER(SEARCH("urgen",U${i})),ISNUMBER(SEARCH("cambio de requer",U${i}))),1,0)`};
 for(const [c,v] of Object.entries(f))cut.getRange(`${c}${i}`).formulas=[[v]];
}
for(const c of ['E','F','G','H','I','K'])cut.getRange(`${c}6:${c}${cutEnd}`).setNumberFormat('dd/mm/yyyy hh:mm');
for(const c of ['L','O','Q'])cut.getRange(`${c}6:${c}${cutEnd}`).setNumberFormat('0.0');
cut.getRange(`A6:W${cutEnd}`).conditionalFormats.addCustom('$P6=1',{fill:'#FFF2E8'});
cut.getRange(`N6:N${cutEnd}`).conditionalFormats.add('containsText',{text:'Retraso',format:{font:{color:'#B5432E',bold:true}}});
const R=c=>`'Corte octubre'!$${c}$6:$${c}$${cutEnd}`;
const metrics=[
 ['Tarjetas que entraron a Terminados',`=SUM(${R('M')})`],
 ['Movimientos a Terminados',`=SUM(${R('J')})`],
 ['Terminadas al corte',`=COUNTIFS(${R('C')},"Terminados")`],
 ['Entradas a tiempo',`=COUNTIFS(${R('N')},"A tiempo")`],
 ['Entradas con retraso',`=COUNTIFS(${R('N')},"Retraso")`],
 ['Tasa de cumplimiento registrada','=IF(SUM(B10:B11)=0,"n.a.",B10/SUM(B10:B11))'],
 ['WIP en Proceso o Testing',`=SUM(${R('R')})`],
 ['En Revisión',`=SUM(${R('S')})`],
 ['Trabajo activo y en revisión','=SUM(B13:B14)'],
 ['Tarjetas HEP nuevas en octubre',`=SUM(${R('T')})`],
 ['Nuevas con urgencia/cambio etiquetado',`=SUMIFS(${R('V')},${R('T')},1)`],
 ['Vencidas y sin cierre al corte',`=SUM(${R('P')})`]
];
if(sim){
 const assumptions=wb.worksheets.getItem('Supuestos simulados');
 const delivery=['2026-08-20T16:00:00','2026-09-03T16:00:00','2026-09-13T16:00:00','2026-09-25T18:00:00','2026-10-01T16:00:00','2026-10-19T07:55:00'];
 const done=d.rows.filter(r=>r.firstDone);
 table(assumptions,['Tarjeta','Vence vigente al registro','Entrada Done real (JSON)','Entrega hipotética local','Resultado simulado','Retraso simulado (días)'],done.map((r,i)=>[r.code,wall(r.dueAtDone),wall(r.firstDone),new Date(delivery[i]+'Z'),null,null]),'SupuestosEntrega',[15,28,29,28,26,27]);
 assumptions.getRange('A1').values=[['ESCENARIO SIMULADO · Fechas hipotéticas de entrega']];
 assumptions.getRange('A2').values=[['Cohorte: 6 tarjetas que entraron a Terminados en octubre. Las fechas de entrega NO proceden del JSON.']];
 assumptions.getRange('A3').values=[['Cuatro entregas hipotéticas son previas a octubre. Se simula cumplimiento por cohorte de registro, no entregas ocurridas solo en octubre.']];
 assumptions.getRange('B6:D11').setNumberFormat('dd/mm/yyyy hh:mm');
 assumptions.getRange('D6:D11').format.fill='#FFF2CC';
 assumptions.getRange('F6:F11').setNumberFormat('0.0');
 for(let i=6;i<=11;i++){
  assumptions.getRange(`E${i}`).formulas=[[`=IF(ISNUMBER(D${i}),IF(D${i}<=B${i},"A tiempo","Retraso"),"Sin fecha")`]];
  assumptions.getRange(`F${i}`).formulas=[[`=IF(ISNUMBER(D${i}),MAX(0,D${i}-B${i}),"Sin fecha")`]];
 }
 assumptions.getRange('A14').values=[['La celda amarilla es un supuesto editable. El vencimiento y el movimiento real del JSON se conservan.']];
 summary.getRange('A2').values=[['Fechas hipotéticas de entrega. Cohorte de registro en octubre, con entregas simuladas de agosto a octubre.']];
 summary.getRange('A2').format.font={name:'Arial',size:10,color:'#A15316',bold:true};
 metrics[3]=['Entregas a tiempo (simulación)',`=COUNTIFS('Supuestos simulados'!$E$6:$E$11,"A tiempo")`];
 metrics[4]=['Entregas con retraso (simulación)',`=COUNTIFS('Supuestos simulados'!$E$6:$E$11,"Retraso")`];
 metrics[5][0]='Cumplimiento simulado de la cohorte';
}
summary.getRange('A7:A18').values=metrics.map(r=>[r[0]]);
summary.getRange('B7:B18').formulas=metrics.map(r=>[r[1]]);
summary.getRange('B7:B18').setNumberFormat('0');summary.getRange('B12').setNumberFormat('0.0%');
summary.getRange('A21:C25').values=[['Estado agrupado','Tarjetas','Porcentaje'],['Terminadas',null,null],['En Proceso',null,null],['Pendientes',null,null],['Total',null,null]];
summary.getRange('A21:C21').format={fill:blue,font:{bold:true,color:'#FFFFFF'}};
for(let i=22;i<=24;i++){summary.getRange(`B${i}`).formulas=[[`=COUNTIFS(${R('D')},A${i})`]];summary.getRange(`C${i}`).formulas=[[`=B${i}/$B$25`]];}
summary.getRange('B25').formulas=[['=SUM(B22:B24)']];summary.getRange('C25').formulas=[['=SUM(C22:C24)']];summary.getRange('C22:C25').setNumberFormat('0.0%');
const pie=summary.charts.add('pie',summary.getRange('A21:B24'));
pie.title='Estado al 31 de octubre';pie.titleTextStyle.typeface='Arial';pie.titleTextStyle.fontSize=14;
pie.legend={position:'bottom',textStyle:{typeface:'Arial',fontSize:12}};
pie.setPosition('E3','M22');
const notes=[
 'Definiciones y lectura de resultados',
 'Universo: 28 tarjetas HEP. Las 44 tarjetas originales se conservan en Tarjetas JSON.',
 'Se excluyen del gráfico 16 tarjetas informativas, separadores y actividades heredadas sin código HEP.',
 'En Proceso agrupa 1 en Proceso y 2 en Revisión. No existe una lista Testing en la exportación.',
 'Velocidad: 6 tarjetas únicas, con 10 entradas a Terminados. HEP-04 volvió a revisión: permanecen 5 cerradas.',
 'Cumplimiento: primera entrada a Terminados de cada tarjeta en octubre frente al due vigente en ese instante.',
 '0 de 6 a tiempo. Las 5 conservadas en Terminados también tienen entrada posterior a su vencimiento.',
 'Los movimientos prueban fechas registradas en Trello, no necesariamente las fechas reales de entrega.',
 '10 altas HEP: 18 tarjetas preexistentes y 28 al cierre. Registrar una tarjeta no demuestra alcance no planificado.',
 '0 nuevas con etiquetas de urgencia/cambio observadas. Alta y Crítica no equivalen a urgencia.',
 'Falta una línea base aprobada para clasificar las 10 altas como cambios de alcance.',
 'Se revirtieron los cambios posteriores al corte. Las fechas de vencimiento históricas no se sustituyen por las actuales.',
 'Celdas calculadas: métricas y columnas D, L:T y V del corte. Cambiar una fecha o lista recalcula sus resultados.',
 'Para actualizar el historial se debe reprocesar el JSON, no solo cambiar la fecha de corte.'
];
if(sim){
 notes[0]='Método del escenario simulado';
 notes[5]='Simulación: entrega hipotética frente al due vigente. Cohorte de 6 tarjetas registradas como Done en octubre.';
 notes[6]='5 de 6 a tiempo (83,3 %) y 1 con 3 días de retraso (16,7 %). HEP-06 es el único retraso simulado.';
 notes[7]='Las fechas simuladas no demuestran entregas reales. El historial original se conserva en Corte octubre y Acciones JSON.';
 notes[12]='El resultado simulado cambia al editar las fechas amarillas de Supuestos simulados. Los estados provienen del JSON.';
 notes[13]='Cuatro fechas simuladas son de agosto/septiembre. La medida corresponde a la cohorte registrada en octubre.';
}
for(let i=0;i<notes.length;i++)summary.getRange(`A${28+i}`).values=[[notes[i]]];
summary.getRange('A28').format.font={bold:true,color:blue,size:13};
summary.getRange('A30:M41').format.font={name:'Arial',size:10,color:grey};
summary.getRange('A44').values=[['Control de importación']];summary.getRange('A44').format.font={bold:true,color:blue,size:13};
summary.getRange('A45:B51').values=[['Tarjetas JSON',44],['Tarjetas HEP',28],['Acciones JSON',566],['Acciones de octubre',302],['Acciones posteriores excluidas del corte',50],['Listas de verificación',36],['Ítems de verificación',126]];
const listMap=new Map(d.raw.lists.map(l=>[l.id,l]));
const codeMap=new Map(d.rows.map(r=>[r.id,r.code]));
const rawRows=d.raw.cards.map(c=>[c.id,codeMap.get(c.id)||'',c.idShort,c.name,listMap.get(c.idList)?.name,c.closed,listMap.get(c.idList)?.closed,local(d.created[c.id]),local(c.start),local(c.due),c.dueComplete,local(c.dateCompleted),local(c.dateLastActivity),c.labels.map(l=>l.name).join('; '),c.badges.checkItems,c.badges.checkItemsChecked,c.desc,c.shortUrl,codeMap.has(c.id)?'HEP incluido':'Fuera del universo HEP']);
const rawEnd=table(raw,['ID Trello','HEP','ID corto','Nombre exportación','Lista exportación','Archivada','Lista archivada','Creada local','Inicio actual','Vence actual','Due completo','Completada actual','Última actividad','Etiquetas actuales','Ítems actuales','Marcados actuales','Descripción actual','URL','Inclusión'],rawRows,'TarjetasFuente',[30,13,11,62,24,14,16,22,22,22,14,22,22,48,16,16,80,44,27]);
raw.getRange('A2').values=[[`Fuente: ${d.sourceName}. Exportación recibida el 10/11/2026. Estado de esta hoja: foto de exportación, no cierre histórico.`]];
raw.getRange('A3').values=[[`SHA-256: ${d.summary.sourceSha256}`]];
raw.getRange(`D6:D${rawEnd}`).format.wrapText=true;
raw.getRange(`A6:S${rawEnd}`).format.rowHeight=48;
for(const c of ['H','I','J','L','M'])raw.getRange(`${c}6:${c}${rawEnd}`).setNumberFormat('dd/mm/yyyy hh:mm');
const actionRows=d.raw.actions.map(a=>[a.id,a.type,new Date(a.date),local(a.date),a.date>='2026-11-01T06:00:00.000Z'?'Posterior':a.date>='2026-10-01T06:00:00.000Z'?'Octubre':'Anterior',a.data.card?.id||'',codeMap.get(a.data.card?.id)||'',a.data.card?.name||'',a.data.listBefore?.name||'',a.data.listAfter?.name||'',compact(a.data.old??{}),compact(a.data)]);
const ae=table(acts,['ID acción','Tipo','Fecha UTC original','Fecha local','Periodo','ID tarjeta','HEP','Nombre en acción','Lista anterior','Lista siguiente','Valores anteriores JSON','Datos de acción JSON'],actionRows,'AccionesFuente',[30,28,33,25,17,30,13,62,24,24,70,100]);
acts.getRange('A2').values=[['Fuente: actions[] del JSON. Todas las 566 acciones se conservan, incluidos eventos sin tarjeta.']];
acts.getRange(`H6:H${ae}`).format.wrapText=true;
acts.getRange(`A6:L${ae}`).format.rowHeight=48;
acts.getRange(`D6:D${ae}`).setNumberFormat('dd/mm/yyyy hh:mm');
acts.getRange(`C6:C${ae}`).setNumberFormat('yyyy-mm-dd"T"hh:mm:ss.000"Z"');
acts.getRange(`D6:E${ae}`).format.horizontalAlignment='center';
const checklistRows=d.raw.checklists.flatMap(c=>c.checkItems.map(it=>[c.id,c.idCard,codeMap.get(c.idCard)||'',c.name,it.id,it.name,it.state,it.pos]));
table(checks,['ID checklist','ID tarjeta','HEP','Lista de verificación','ID ítem','Texto del ítem','Estado exportación','Posición'],checklistRows,'ItemsFuente',[30,30,13,52,30,100,24,22]);
checks.getRange('A2').values=[['Fuente: checklists[] del JSON. 36 listas y 126 ítems. Sus casillas corresponden a la exportación, no al corte de octubre.']];
checks.getRange('D6:F131').format.wrapText=true;
checks.getRange('A6:H131').format.rowHeight=54;
wb.recalculate();
const actual=summary.getRange('B7:B18').values.map(r=>r[0]);
const expected=sim?[6,10,5,5,1,5/6,1,2,3,10,0,3]:[6,10,5,0,6,0,1,2,3,10,0,3];
if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error('Métricas distintas: '+JSON.stringify(actual));
const original=cut.getRange('C13').values[0][0];
cut.getRange('C13').values=[['Terminados']];wb.recalculate();
if(summary.getRange('B13').values[0][0]!==0)throw Error('WIP no recalcula');
cut.getRange('C13').values=[[original]];wb.recalculate();
if(sim){
 const a=wb.worksheets.getItem('Supuestos simulados');
 const prior=a.getRange('D6').values;
 a.getRange('D6').values=[[new Date('2026-08-22T16:00:00Z')]];wb.recalculate();
 if(summary.getRange('B10').values[0][0]!==4)throw Error('Supuesto de entrega no recalcula');
 a.getRange('D6').values=prior;wb.recalculate();
}
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:40},maxChars:2000});
await fs.writeFile(path.join(base,sim?'verificacion-excel-simulado.json':'verificacion-excel.json'),JSON.stringify({expected,actual,errors:errors.ndjson},null,2));
await fs.mkdir(output,{recursive:true});
await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(output,bookName));
for(const [sheetName,range,file] of [['Resumen','A1:M26','excel-resumen.png'],['Corte octubre','A5:D15','excel-corte.png'],['Tarjetas JSON','A5:G13','excel-tarjetas.png'],['Acciones JSON','A5:G12','excel-acciones.png'],['Checklists JSON','C5:F11','excel-checklists.png']]){
 const png=await wb.render({sheetName,range,scale:1.5,format:'png'});
 await fs.writeFile(path.join(base,sim?file.replace('.png','-simulado.png'):file),new Uint8Array(await png.arrayBuffer()));
}
if(sim){const png=await wb.render({sheetName:'Supuestos simulados',range:'A1:F14',scale:1.5,format:'png'});await fs.writeFile(path.join(base,'excel-supuestos-simulado.png'),new Uint8Array(await png.arrayBuffer()));}
console.log(JSON.stringify({file:path.join(output,bookName),actual,errors:errors.ndjson}));
