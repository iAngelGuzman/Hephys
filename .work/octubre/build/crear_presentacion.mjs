import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const here=path.dirname(fileURLToPath(import.meta.url));
const base=path.resolve(here,'..');
const root=path.resolve(here,'../../..');
const sim=process.argv.includes('--simulado');
const output=path.join(root,'outputs',sim?'reporte-octubre-2026-simulado':'reporte-octubre-2026');
const deckName=sim?'HEPHYS_Resultados_Octubre_2026_Simulado.pptx':'HEPHYS_Resultados_Octubre_2026_Final.pptx';
const excelName=sim?'HEPHYS_Analisis_Octubre_2026_Simulado.xlsx':'HEPHYS_Analisis_Octubre_2026.xlsx';
const imageDir=sim?'diapositivas-simulado':'diapositivas';
const SKILL='C:/Users/JoseANG3L/.codex/plugins/cache/openai-primary-runtime/presentations/26.1105.12137/skills/presentations';
const PYTHON='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1105-1297-0_26.1105.1297.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1105-1297-0_26.1105.1297.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const d=JSON.parse(await fs.readFile(path.join(base,'analisis.json'),'utf8'));
const p=Presentation.create({slideSize:{width:1280,height:720}});
const BLUE='#153D6B',INK='#172E49',MUTED='#597088',LIGHT='#EDF3F8',WHITE='#FFFFFF',ORANGE='#C6771B',GREEN='#196B24';
const F='Arial';
function text(s,value,x,y,w,h,size=26,bold=false,color=INK){
 const sh=s.shapes.add({geometry:'textbox',name:'texto',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=value;sh.text.style={fontFamily:F,fontSize:size,bold,color,verticalAlignment:'top',wrap:true,insets:0};
 return sh;
}
function slide(title,notes='',dark=false){
 const s=p.slides.add();s.background.fill=WHITE;
 text(s,title,64,45,1152,72,44,true,BLUE);
 text(s,sim?'ESCENARIO SIMULADO · HEPHYS · Universidad Veracruzana':'HEPHYS · Universidad Veracruzana',64,677,1060,24,16,false,dark?'#C9D9E9':MUTED);
 text(s,String(p.slides.items.length).padStart(2,'0'),1174,677,42,24,16,false,dark?'#C9D9E9':MUTED);
 s.speakerNotes.text=`Fuente primaria: xavq6Elk - hephys(3).json, tablero HEPHYS, exportación aportada el 10/11/2026. SHA-256 ${d.summary.sourceSha256}. Periodo [2026-10-01 00:00, 2026-11-01 00:00), America/Mexico_City (UTC-6). Universo: 28 tarjetas HEP. Se revierten los cambios posteriores al corte usando actions[]. ${notes}`;
 if(sim)s.speakerNotes.text='ESCENARIO SIMULADO autorizado por el usuario. Fechas hipotéticas de entrega, no comprobadas. La cohorte son seis tarjetas con entrada a Terminados en octubre; cuatro entregas hipotéticas ocurrieron antes de octubre. Se conserva el historial original. '+s.speakerNotes.text;
 return s;
}
function table(s,values,x,y,w,h,widths,font=23){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,columnWidths:widths,values});
 t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({textStyle:{fontFamily:F,fontSize:font,color:INK},margins:{left:12,right:12,top:7,bottom:7},anchor:'center'});
 for(let r=0;r<values.length;r++)t.rows[r].height=h/values.length;
 for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++)t.getCell(r,c).fill=r===0?BLUE:(r%2===0?LIGHT:WHITE);
 t.cells.block({row:0,column:0,rowCount:1,columnCount:values[0].length}).assign({textStyle:{fontFamily:F,fontSize:font,bold:true,color:WHITE}});
 t.borders.assign({fill:'#FFFFFF',width:1,style:'solid'});
 return t;
}
const date=v=>v?`${v.slice(8,10)}/${v.slice(5,7)}`:'n.a.';
const n1=v=>v.toFixed(1).replace('.',',');
const cover=slide('','',true);cover.background.fill=BLUE;
text(cover,sim?'Universidad Veracruzana · Escenario simulado':'Universidad Veracruzana',64,58,1080,50,30,true,WHITE);
text(cover,'Reporte de resultados\nOctubre de 2026',64,198,1140,170,68,true,WHITE);
text(cover,'Hephys: sistema web para la gestión de trámites escolares\nFacultad de Estadística e Informática',64,413,1100,88,29,false,'#DFEAF5');
text(cover,'José Ángel Guzmán Zavaleta',64,574,1100,45,28,true,WHITE);
text(cover,sim?'Fechas de entrega hipotéticas. Cohorte registrada en octubre.':'Corte al 31 de octubre de 2026',64,627,1100,30,22,false,'#DFEAF5');
cover.speakerNotes.text+=' El PDF Reporte de Resultados - Guzman Zavaleta Jose Angel-1.pdf corresponde a septiembre y se usa como referencia de estructura. Sus cifras no se trasladan a octubre.';

const s2=slide('Estado al 31 de octubre','Datos en Excel: Resumen!A21:C25 y Corte octubre!A6:D33. En la gráfica, En Proceso agrupa En Proceso (1) y En Revisión (2). Se excluyen 16 tarjetas informativas, separadores y actividades heredadas sin código HEP.');
text(s2,'28 tareas HEP en el plan completo',64,121,1100,42,26,false,MUTED);
const pie=s2.charts.add('pie',{position:{left:54,top:187,width:613,height:406},categories:['Terminadas','En Proceso','Pendientes'],series:[{name:'Tarjetas',values:[5,3,20],points:[{idx:0,fill:'#156082'},{idx:1,fill:'#E97132'},{idx:2,fill:GREEN}]}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:20}},dataLabels:{showPercent:true,showValue:false,position:'bestFit',numberFormatCode:'0.0%',textStyle:{fontSize:24,bold:true,fill:WHITE}},chartFill:WHITE,chartLine:{fill:'none',width:0}});
applyPresentationChartFont(pie,{fontFamily:F});
text(s2,'5  Terminadas',738,205,460,60,39,true,BLUE);
text(s2,'17,9 % del total',738,265,450,35,25,false,MUTED);
text(s2,'3  En Proceso',738,343,460,60,39,true,ORANGE);
text(s2,'1 en Proceso y 2 en Revisión',738,402,450,60,25,false,MUTED);
text(s2,'20  Pendientes',738,500,470,55,39,true,INK);
text(s2,'71,4 % del plan completo',738,558,450,36,25,false,MUTED);
text(s2,sim?'Estado del JSON al corte. La simulación solo cambia las fechas de entrega.':'El total incluye tareas del plan con vencimiento posterior a octubre.',64,622,1140,40,21,false,MUTED);

const s3=slide(sim?'Cumplimiento en el escenario simulado':'Velocidad y cumplimiento registrado',sim?'Excel: Supuestos simulados!A6:F11. Fechas hipotéticas de entrega: HEP-01 20/08 16:00, HEP-02 03/09 16:00, HEP-03 13/09 16:00, HEP-04 25/09 18:00, HEP-05 01/10 16:00, HEP-06 19/10 07:55. Se comparan con due vigentes al primer registro de Done. HEP-06 acumula 3 días de retraso. Resultado hipotético: 5/6=83,3% a tiempo, 1/6=16,7% tarde. Se conserva el historial en Corte octubre.':'Excel: Corte octubre!H6:O33. Las primeras entradas a Terminados se comparan con el due vigente en esa acción. HEP-03 tenía due 14/09 al primer cierre y pasó a 18/09 el 29/10. HEP-04 entró a Terminados el 14/10 y volvió a En Revisión el 16/10. Se observan 10 movimientos, 6 tarjetas únicas y 5 conservadas al corte. El JSON no certifica fechas reales de entrega académica.');
text(s3,sim?'6 tarjetas registradas como terminadas en octubre':'6 tarjetas únicas entraron a Terminados',64,126,1120,45,sim?31:34,true,INK);
text(s3,'10 movimientos registrados. 5 tarjetas permanecían terminadas al cierre.',64,180,1120,40,25,false,MUTED);
const done=d.rows.filter(r=>r.firstDone);
const simDates=['2026-08-20','2026-09-03','2026-09-13','2026-09-25','2026-10-01','2026-10-19'];
table(s3,sim?[['Tarjeta','Vencimiento','Entrega hipotética','Resultado'],...done.map((r,i)=>[r.code,date(r.dueAtDone),date(simDates[i]),i===5?'Retraso de 3 días':'A tiempo'])]:[['Tarjeta','Vencimiento vigente','Entrada a Done','Retraso (días)'],...done.map(r=>[r.code,date(r.dueAtDone),date(r.firstDone),n1(r.delayDoneDays)])],64,244,1152,300,sim?[190,280,350,332]:[190,350,320,292],23);
text(s3,sim?'Simulación: 5 a tiempo (83,3 %) y 1 con retraso (16,7 %).':'Cumplimiento: 0 % a tiempo y 100 % con retraso (0 de 6 y 6 de 6).',64,568,1148,40,28,true,BLUE);
text(s3,sim?'Cohorte de registro en octubre. Cuatro entregas hipotéticas son de agosto/septiembre.\nLas fechas originales de entrada a Terminados se conservan en el Excel.':'HEP-04 volvió a revisión. Las 5 conservadas también registran retraso. Fechas locales UTC-6.\nLos movimientos en Trello no prueban la fecha real de entrega.',64,612,1152,54,20,false,MUTED);

const s4=slide('Trabajo pendiente de cierre','Excel: Corte octubre!C6:C33, K6:L33 y P6:S33. Edades exactas al 01/11/2026 00:00 local. No existe lista Testing. En Revisión se reporta aparte y solo se agrupa en el gráfico. El término estancada se interpreta como permanencia sin salida al corte, no como prueba de inactividad.');
text(s4,'WIP estricto: 1 tarjeta en Proceso. Testing: sin lista equivalente.',64,125,1152,53,29,true,INK);
const active=d.rows.filter(r=>['En Proceso','En Revisión'].includes(r.list));
table(s4,[['Tarjeta','Lista al corte','Días en la lista','Días vencida'],...active.map(r=>[r.code,r.list,n1(r.ageDays),n1(r.overdueDays)])],64,216,1152,230,[190,382,290,290],25);
text(s4,'La revisión concentra la espera',64,491,1100,46,34,true,BLUE);
text(s4,'HEP-04 y HEP-07 acumulan más de 15 días en revisión.\nAl incluirlas, hay 3 tareas abiertas en etapas activas y todas están vencidas.',64,551,1152,95,27,false,INK);

const s5=slide(sim?'Retraso simulado y riesgos técnicos':'Retrasos y riesgos materializados',sim?'El escenario propone una entrega hipotética de HEP-06 el 19/10, frente a due 16/10: tres días tarde. Como causa de ejemplo se plantean ajustes del modelo y pruebas transaccionales, sin afirmar que sea una causa real probada. Las referencias a HEP-08 y a la cola de revisión se conservan del historial original.':'Hechos del JSON: HEP-05 y HEP-06 entraron a Terminados el 27/10, después de sus due. HEP-08 cambió su título de ASP.NET a PHP el 16/10 y de PHP a Django el 28/10 local. HEP-04 salió de Terminados a revisión el 16/10. No hay comentarios de octubre que expliquen causalidad. El PDF de septiembre menciona complejidad de BD, dependencia académica y multitarea. Se conservan como hipótesis a confirmar, no como causas demostradas de octubre.');
table(s5,[[sim?'Supuesto o referencia':'Hecho observado','Riesgo y efecto'],sim?['HEP-06: entrega hipotética el 19/10','3 días después del vencimiento del 16/10.']:['HEP-05 y HEP-06 cierran el 27/10','Atraso técnico registrado: 24,7 y 10,7 días.'],['HEP-08: ASP.NET, PHP y después Django','Desalineación tecnológica del plan.\nSeguía en Proceso al vencer el 30/10.'],['HEP-04 vuelve a revisión.\nHEP-07 supera 15 días en revisión.','El paso a Terminados no asegura cierre estable.\nLa validación mantiene trabajo abierto.']],64,151,1152,345,[520,632],25);
text(s5,sim?'Hipótesis del ejemplo':'Causas por confirmar',64,529,1100,42,32,true,BLUE);
text(s5,sim?'El ejemplo atribuye el retraso de HEP-06 a ajustes del modelo y pruebas transaccionales. Esta causa es hipotética y no representa un hecho confirmado.':'Complejidad transaccional, dependencia de revisión académica y multitarea aparecen en el reporte de septiembre. El JSON de octubre no demuestra su causa ni su peso.',64,582,1152,76,25,false,MUTED);

const s6=slide('Desviación de alcance','Excel: Corte octubre!E6:E33 y T6:V33; Tarjetas JSON!N6:N49. Diez altas HEP en octubre: HEP-04, HEP-07, HEP-13 a HEP-18, HEP-27 y HEP-28. Se examinan etiquetas de urgencia o cambio de requerimiento, sin equiparar Alta o Crítica. Las etiquetas son las observadas en la foto JSON. Sin línea base aprobada ni historial completo de asignación de etiquetas, no se puede concluir ausencia de cambios no planificados.');
text(s6,'10 nuevas tarjetas HEP registradas',64,143,1120,64,42,true,BLUE);
text(s6,'El registro pasó de 18 a 28 tarjetas durante octubre (+55,6 %).',64,223,1120,52,28,false,INK);
text(s6,'Altas: HEP-04, HEP-07, HEP-13 a HEP-18, HEP-27 y HEP-28.',64,290,1120,75,26,false,MUTED);
text(s6,'0 con urgencia o cambio de requerimiento etiquetado',64,397,1130,75,34,true,INK);
text(s6,'El alta en Trello puede formalizar trabajo ya previsto. Sin una línea base aprobada no es posible clasificar esas altas como alcance no planificado.',64,490,1120,108,30,false,INK);
text(s6,'Las etiquetas Alta y Crítica no se interpretan automáticamente como urgencias.',64,620,1120,40,22,false,MUTED);

const s7=slide('Del JSON al Excel utilizado',`El Excel adjunto ${excelName} conserva las tablas de Tarjetas JSON, Acciones JSON y Checklists JSON. ${sim?'Supuestos simulados añade seis fechas hipotéticas y sus fórmulas.':'Los cálculos usan el historial.'} Se conserva el JSON aportado sin modificar. 44 tarjetas, 566 acciones, 9 listas, 36 checklists y 126 ítems. Universo de análisis: 28 HEP. 302 acciones en octubre, 50 posteriores se revierten. SHA-256 completo en Tarjetas JSON!A3. La imagen representa el Excel generado y no sustituye sus datos editables.`);
text(s7,'44 tarjetas · 566 acciones · 36 checklists · 126 ítems',64,128,1152,43,28,true,BLUE);
s7.images.add({blob:new Uint8Array(await fs.readFile(path.join(base,sim?'excel-resumen-simulado.png':'excel-resumen.png'))),contentType:'image/png',fit:'contain',alt:sim?'Resumen del Excel del escenario simulado':'Resumen del Excel utilizado para el análisis de octubre',position:{left:64,top:195,width:710,height:355}});
text(s7,sim?'6 hojas de trabajo':'5 hojas de trabajo',830,201,380,45,31,true,INK);
text(s7,sim?'Resumen y corte histórico\nSupuestos simulados\nTarjetas y acciones\nÍtems de checklist':'Resumen y corte histórico\nTarjetas completas\nHistorial de acciones\nÍtems de checklist',830,265,376,196,26,false,INK);
text(s7,'302 acciones en octubre.\n50 posteriores se revierten.',830,486,376,75,25,false,MUTED);
text(s7,'Excel utilizado: '+excelName,64,585,1152,40,sim?23:26,true,BLUE);
text(s7,`JSON conservado sin cambios. SHA-256: ${d.summary.sourceSha256.slice(0,20)}…`,64,634,1152,28,19,false,MUTED);

const s8=slide('Plan técnico para noviembre','Plan propuesto el 10/11/2026, separado de los resultados de octubre. Responsables propuestos: desarrollo y responsable académico por confirmar. Fechas futuras 11-30 noviembre. Los hitos son objetivos, no resultados ya obtenidos. No se alteran fechas del tablero desde este reporte.');
table(s8,[['Fecha objetivo','Acción técnica','Criterio de cierre'],['11–13 nov.','Consolidar Django/MySQL y HEP-08.\nProbar PDF y permisos de HEP-09.','Sin migraciones pendientes.\nRoles, rollback y bitácora probados.'],['16–20 nov.','HEP-10: dictamen de Inglés.\nProteger resolución y descarga.','PDF inválido, CSRF e IDOR bloqueados.\nRollback comprobado.'],['23–27 nov.','Vincular software con capítulo 3.\nAtender observaciones HEP-04/07.','Versión fechada y recepción.\nAprobación en registro separado.'],['30 nov.','Revisar WIP antes del nuevo bloque.\nIniciar solo si hay capacidad.','WIP máximo 2 y revisión en 48 h.\nExportación mensual conservada.']],64,147,1152,385,[195,475,482],23);
text(s8,'Las fechas son objetivos propuestos de noviembre. El seguimiento conserva el plan original y registra cualquier reprogramación y su motivo.',64,583,1152,73,25,false,MUTED);

const s9=slide('Control de las desviaciones','Acciones de gestión propuestas para noviembre. La meta de 80% se plantea para nuevos compromisos aprobados con fecha válida y no se presenta como resultado. Debido a la falta de línea base, registrar todo cambio nuevo con motivo, impacto y aprobación permite medir desviación de alcance en el siguiente corte.');
table(s9,[['Desviación de octubre','Regla de seguimiento en noviembre'],['Cierres tardíos y reaperturas','Separar entrega, revisión y aprobación.\nConservar due original y motivo de cada cambio.'],['Dos expedientes retenidos en revisión','Asignar responsable y respuesta objetivo de 48 h.\nEscalar observaciones antes de abrir más trabajo.'],['Diez altas sin clasificación de cambio','Registrar motivo, impacto y autorización del alta.\nEtiquetar urgencias y cambios cuando aplique.'],['Datos que no prueban la entrega real','Conservar JSON, Excel y evidencia por tarjeta.\nMeta propuesta: ≥80 % a tiempo en compromisos nuevos.']],64,150,1152,410,[440,712],24);
text(s9,'Indicadores del siguiente corte: cumplimiento, reaperturas, antigüedad en revisión y tarjetas añadidas con cambio autorizado.',64,594,1152,65,25,false,MUTED);

await fs.mkdir(path.join(base,imageDir),{recursive:true});
for(const [i,s] of p.slides.items.entries()){
 const png=await p.export({slide:s,format:'png',scale:1.25});
 await fs.writeFile(path.join(base,imageDir,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(base,sim?'candidato-simulado.pptx':'candidato.pptx');
await (await PresentationFile.exportPptx(p)).save(candidate);
await fs.mkdir(output,{recursive:true});
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:path.join(output,deckName),pythonExecutable:PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','3','--require-native-table-slide','4','--require-native-table-slide','5','--require-native-table-slide','8','--require-native-table-slide','9'],requiredNativeChartOwnerSlides:[2],requiredNativeTableOwnerSlides:[3,4,5,8,9],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[F]},verifyArtifactToolImport:true,receiptPath:path.join(base,sim?`validacion-presentacion-simulado-${Date.now()}.json`:'validacion-presentacion.json')});
await fs.writeFile(path.join(base,sim?'finalizacion-simulado.json':'finalizacion.json'),JSON.stringify(result,null,2));
await fs.writeFile(path.join(base,sim?'presentacion-simulado.json':'presentacion.json'),JSON.stringify(p.toProto()));
console.log(JSON.stringify({file:result.finalPath,layout:result.presentationLayout,chart:result.nativeChartValidation}));
