"""Arnés temporal: pruebas funcionales aisladas, sin conexión al MySQL real."""
import os
import sys
import tempfile
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
carpeta_temporal = Path(__file__).resolve().parent / "tmp_pruebas"
carpeta_temporal.mkdir(exist_ok=True)
tempfile.tempdir = str(carpeta_temporal)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
from django.conf import settings

settings.DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:",
}}
settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
settings.SECURE_SSL_REDIRECT = False
logging.disable(logging.CRITICAL)

import django
django.setup()
from django.core.management import call_command

call_command("test", *(sys.argv[1:] or ["tests.test_ingles"]), interactive=False, verbosity=2)
