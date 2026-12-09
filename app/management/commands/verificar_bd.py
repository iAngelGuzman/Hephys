"""
Comprueba que la conexión a MySQL funciona y que el esquema está completo.

Uso:
    python manage.py verificar_bd

Sirve como evidencia para la tesis (Semana 8): muestra motor, versión,
juego de caracteres, modo estricto, motor transaccional de las tablas y si
las tablas del modelo relacional existen.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.solicitud import (
    BitacoraTransaccional,
    ComprobanteIngles,
    ComprobantePago,
    Solicitud,
)
from app.models.traspaso import DetalleTraspaso, Traspaso
from app.models.usuario import User

MODELOS_REQUERIDOS = (
    User,
    Estudiante,
    Secretaria,
    Solicitud,
    BitacoraTransaccional,
    ComprobantePago,
    ComprobanteIngles,
    Traspaso,
    DetalleTraspaso,
)

TABLAS_EN_DESUSO = (
    "detalle_traspasos",
    "documentos_solicitud",
    "certificados_ingles",
    "catalogo_tramites",
    "requisitos_tramite",
    "observaciones_solicitud",
    "auth_group",
    "auth_group_permissions",
    "usuarios_groups",
    "usuarios_user_permissions",
)


class Command(BaseCommand):
    help = "Verifica la conexión a MySQL y la estructura de la base de datos."

    def handle(self, *args, **options):
        try:
            connection.ensure_connection()
        except Exception as error:  # pragma: no cover - depende del servidor
            raise CommandError(
                "No se pudo conectar a la base de datos. Revisa las variables "
                f"DB_* del archivo .env.\nDetalle: {error}"
            ) from error

        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]

            cursor.execute("SELECT DATABASE()")
            base = cursor.fetchone()[0]

            cursor.execute("SELECT @@character_set_database, @@collation_database")
            charset, collation = cursor.fetchone()

            cursor.execute("SELECT @@sql_mode")
            sql_mode = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT TABLE_NAME, ENGINE
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = DATABASE()
                ORDER BY TABLE_NAME
                """
            )
            tablas = cursor.fetchall()
            existentes = {nombre for nombre, _ in tablas}
            errores_esquema = []
            for modelo in MODELOS_REQUERIDOS:
                tabla = modelo._meta.db_table
                if tabla not in existentes:
                    errores_esquema.append(f"Falta la tabla {tabla}")
                    continue
                columnas = {
                    campo.name
                    for campo in connection.introspection.get_table_description(cursor, tabla)
                }
                faltantes = sorted(
                    campo.column
                    for campo in modelo._meta.local_concrete_fields
                    if campo.column not in columnas
                )
                if faltantes:
                    errores_esquema.append(
                        f"Faltan columnas en {tabla}: {', '.join(faltantes)}"
                    )

        self.stdout.write(self.style.SUCCESS("Conexión correcta"))
        self.stdout.write(f"  Motor:        {connection.vendor} ({connection.settings_dict['ENGINE']})")
        self.stdout.write(f"  Base:         {base}")
        self.stdout.write(f"  Servidor:     MySQL {version}")
        self.stdout.write(f"  Charset:      {charset} / {collation}")
        self.stdout.write(f"  sql_mode:     {sql_mode}")
        self.stdout.write(f"  Tablas:       {len(tablas)}")

        if "STRICT_TRANS_TABLES" not in sql_mode:
            self.stdout.write(
                self.style.WARNING(
                    "  Aviso: el modo estricto no está activo en esta conexión."
                )
            )

        if errores_esquema:
            raise CommandError(
                "El esquema no coincide con los modelos de Hephys. "
                "Revisa el historial y el plan de migraciones.\n"
                + "\n".join(errores_esquema)
            )
        self.stdout.write(
            self.style.SUCCESS(
                "  Tablas y columnas requeridas de Inglés y Equivalencia/Revalidación verificadas."
            )
        )

        en_desuso = [tabla for tabla in TABLAS_EN_DESUSO if tabla in existentes]
        if en_desuso:
            self.stdout.write(
                self.style.WARNING(
                    "  Aviso: siguen existiendo tablas en desuso: "
                    + ", ".join(en_desuso)
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("  No hay tablas en desuso.")
            )

        no_innodb = [
            (nombre, motor)
            for nombre, motor in tablas
            if motor and motor.upper() != "INNODB"
        ]
        if no_innodb:
            self.stdout.write(
                self.style.WARNING(
                    "  Aviso: estas tablas no usan InnoDB (sin transacciones): "
                    + ", ".join(f"{n} ({m})" for n, m in no_innodb)
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("  Todas las tablas usan InnoDB (ACID).")
            )
