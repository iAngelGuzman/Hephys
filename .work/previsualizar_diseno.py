"""Vista local con datos ficticios y base en memoria; no usa la base habitual."""
import os
import sys
import logging
from pathlib import Path
from wsgiref.simple_server import make_server

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
from django.conf import settings
settings.DEBUG=True
settings.ALLOWED_HOSTS=['127.0.0.1','localhost','testserver']
settings.DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':':memory:'}}
settings.CACHES={'default':{'BACKEND':'django.core.cache.backends.locmem.LocMemCache'}}
settings.SECURE_SSL_REDIRECT=False
settings.STORAGES={'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},'staticfiles':{'BACKEND':'django.contrib.staticfiles.storage.StaticFilesStorage'}}
settings.PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher']
import django
django.setup()
from django.core.management import call_command
call_command('migrate',interactive=False,verbosity=0)
from app.models.usuario import User
from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import Solicitud
from app.models.traspaso import Traspaso, DetalleTraspaso
for username,rol,name in [('demo_secretaria','secretaria_grupo','Elena García'),('demo_admin','administrador','Ana Martínez'),('demo_coordinacion','coordinador','Carlos Ramírez'),('demo_alumno','alumno','María Fernanda López')]:
 User.objects.create_user(username,password='VistaHephys2026!',rol=rol,first_name=name)
sec=Secretaria.objects.create(user=User.objects.get(username='demo_secretaria'))
est=Estudiante.objects.create(user=User.objects.get(username='demo_alumno'),nombres='María Fernanda',apellido_paterno='López',apellido_materno='Hernández',matricula='S23000001',carrera=Estudiante.ProgramaEducativo.LIS,semestre=7,secretaria=sec,numero_bajas=0)
for tipo,estado in [('ingles','pendiente'),('constancia','aceptada'),('traspaso','pendiente_academica')]:
 s=Solicitud.objects.create(estudiante=est,tipo_tramite=tipo,estado=estado,observaciones='Solicitud de revisión de mi trámite escolar.')
 if tipo=='traspaso':
  t=Traspaso.objects.create(solicitud=s,institucion_origen='Universidad de origen',carrera_origen='Ingeniería de Software')
  DetalleTraspaso.objects.create(traspaso=t,materia_origen='Bases de datos',creditos_origen=8,calificacion_origen=90)
from django.core.wsgi import get_wsgi_application
from django.contrib.staticfiles.handlers import StaticFilesHandler
logging.getLogger('django.server').setLevel(logging.WARNING)
if __name__=='__main__':
 print('Vista local: http://127.0.0.1:8765/ — datos ficticios',flush=True)
 with make_server('127.0.0.1',8765,StaticFilesHandler(get_wsgi_application())) as server:
  server.serve_forever()
