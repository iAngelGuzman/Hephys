import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,PresentationFile} from '@oai/artifact-tool';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../../..');
const sim=process.argv.includes('--simulado');
const p=await PresentationFile.importPptx(await FileBlob.load(path.join(root,sim?'outputs/reporte-octubre-2026-simulado/HEPHYS_Resultados_Octubre_2026_Simulado.pptx':'outputs/reporte-octubre-2026/HEPHYS_Resultados_Octubre_2026_Entrega.pptx')));
const dest=path.resolve(here,sim?'../revision-final-simulado':'../revision-final');
await fs.mkdir(dest,{recursive:true});
for(const [i,s] of p.slides.items.entries()){
 const blob=await p.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(dest,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));
}
console.log('9 diapositivas finales renderizadas.');
