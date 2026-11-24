from pathlib import Path
import re

for filename in ['css/topbar.css','css/sidebar.css','css/institucional.css','usuario/css/auth.css']:
 path=Path('public/static')/filename
 text=path.read_text(encoding='utf-8')
 comments=[]
 text=re.sub(r'/\*.*?\*/',lambda m:comments.append(m.group(0)) or '',text,flags=re.S)
 depth=0
 line=''
 result=[]
 for part in re.split(r'([{};])',text):
  if part=='{':
   result.append('  '*depth+re.sub(r'\s+',' ',line).strip()+' {')
   line='';depth+=1
  elif part==';':
   if line.strip():result.append('  '*depth+line.strip()+';')
   line=''
  elif part=='}':
   if line.strip():result.append('  '*depth+line.strip()+';')
   line='';depth-=1;result.append('  '*depth+'}')
   if not depth:result.append('')
  else:line+=part
 assert depth==0
 path.write_text('\n'.join(comments+result).strip()+'\n',encoding='utf-8')
