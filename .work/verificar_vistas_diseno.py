import runpy
from pathlib import Path
import json
import re

runpy.run_path(str(Path(__file__).with_name('previsualizar_diseno.py')))
from django.test import Client
from django.urls import reverse
from django.contrib.staticfiles import finders
from app.models.usuario import User

cases={
 None:['usuario:login','usuario:registrar_alumno'],
 'demo_alumno':['solicitud:lista_tramites','solicitud:solicitar_ingles','solicitud:solicitar_traspaso','estudiante:mis_solicitudes','estudiante:historial_solicitudes'],
 'demo_secretaria':['secretaria:dashboard','secretaria:historial_solicitudes'],
 'demo_coordinacion':['coordinacion:dashboard','coordinacion:historial',('coordinacion:detalle_traspaso',[3])],
 'demo_admin':['administrador:dashboard','administrador:control_usuarios','administrador:solicitudes_pendientes','administrador:historial_solicitudes','administrador:configurar_examenes','administrador:configurar_altas_bajas','administrador:subir_oferta_pdf','administrador:gestion_cupos'],
}
records=[]
for username,routes in cases.items():
 client=Client()
 if username:client.force_login(User.objects.get(username=username))
 for route in routes:
  name,args=route if isinstance(route,tuple) else (route,[])
  response=client.get(reverse(name,args=args))
  assert response.status_code==200,(name,response.status_code)
  text=response.content.decode()
  assert '<html lang="es">' in text
  assert 'vendor/bootstrap/bootstrap.min.css' in text
  assert 'vendor/fontawesome/css/solid.min.css' in text
  assert text.count('<html ')==1 and text.count('<body ')==1,name
  assert text.count('vendor/bootstrap/bootstrap.min.css')==1,name
  assert text.count('vendor/bootstrap/bootstrap.bundle.min.js')==1,name
  if username:
   assert text.count('aria-current="page"')==1,name
   expected={'demo_alumno':3,'demo_secretaria':2,'demo_admin':4,'demo_coordinacion':2}[username]
   assert len(re.findall(r'class="menu-item(?: activo)?"',text))==expected,name
  for asset in re.findall(r'(?:src|href)="/static/([^"?]+)',text):
   assert finders.find(asset),(name,asset)
  records.append({'vista':name,'estado':response.status_code,'perfil':username})
print(json.dumps(records,ensure_ascii=False,indent=2))
Path('.work/diseno_verificacion.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
