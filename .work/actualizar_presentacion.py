from pathlib import Path
import re

registro=Path('templates/usuario/registrar_alumno.html')
text=registro.read_text(encoding='utf-8')
body=text.split('<body>',1)[1].split('<script ',1)[0]
for label,field in [('Nombre(s)','nombres'),('Apellido Paterno','apellido_paterno'),('Apellido Materno','apellido_materno'),('Programa Educativo','carrera'),('Semestre','semestre'),('Matrícula','matricula'),('Contraseña','password'),('Secretario(a) de Grupo','secretaria')]:
 body=body.replace(f'<label class="form-label">{label}</label>',f'<label class="form-label" for="{{{{ form.{field}.id_for_label }}}}">{label}</label>')
registro.write_text('''{% extends "usuario/base_auth.html" %}
{% load static %}
{% block title %}Crear cuenta de estudiante{% endblock %}
{% block body_class %}auth-registration{% endblock %}
{% block content %}
<span class="auth-section-label">REGISTRO DE ESTUDIANTES</span>
'''+body+'''{% endblock %}
{% block extra_js %}
<script src="{% static 'js/solo_letras.js' %}"></script>
<script src="{% static 'usuario/js/registro.js' %}"></script>
{% endblock %}
''',encoding='utf-8')

icons={'bi-arrow-left':'fa-arrow-left','bi-people':'fa-users','bi-people-fill':'fa-users','bi-upload':'fa-arrow-up-from-bracket','bi-exclamation-triangle-fill':'fa-triangle-exclamation','bi-pencil-square':'fa-pen-to-square','bi-search':'fa-magnifying-glass','bi-eye-slash':'fa-eye-slash','bi-eye':'fa-eye','bi-person-check':'fa-user-check','bi-person-dash':'fa-user-minus','bi-person-plus-fill':'fa-user-plus','bi-clock-history':'fa-clock-rotate-left'}
for root,pattern in [('templates','*.html'),('public/static','*.js')]:
 for path in Path(root).rglob(pattern):
  if 'vendor' in path.parts:continue
  original=path.read_text(encoding='utf-8')
  text=original
  for before,after in sorted(icons.items(),key=lambda p:-len(p[0])):
   text=re.sub(r'\b'+before+r'\b',after,text)
  text=text.replace('class="bi ', 'class="fa-solid ')
  text=re.sub(r'(<i\b[^>]*)(?<!true")></i>',lambda m:m.group(0) if 'aria-hidden=' in m.group(0) else m.group(1)+' aria-hidden="true"></i>',text)
  if text!=original:path.write_text(text,encoding='utf-8')

password=Path('public/static/usuario/js/mostrar_password.js')
text=password.read_text(encoding='utf-8').replace('boton.setAttribute("aria-label",', 'boton.setAttribute("aria-pressed", String(oculta));\n      boton.setAttribute("aria-label",')
password.write_text(text,encoding='utf-8')
