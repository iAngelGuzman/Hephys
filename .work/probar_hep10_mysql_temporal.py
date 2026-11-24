"""Ejecuta las pruebas sobre una instancia local desechable de MySQL."""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time

import MySQLdb


MYSQLD = Path(r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe")
WORKSPACE = Path(__file__).resolve().parent
TESTS = ("tests.test_ingles", "tests.test_ingles_panel", "tests.test_traspaso", "tests.test_roles")


def run(directory):
    data = directory / "data"
    base_args = [str(MYSQLD), "--no-defaults", f"--basedir={MYSQLD.parents[1]}",
                 f"--datadir={data}", "--innodb-buffer-pool-size=64M", "--mysqlx=OFF"]
    subprocess.run([*base_args, "--initialize-insecure", "--console"], check=True, timeout=80)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    password = secrets.token_hex(24)
    startup = directory / "init.sql"
    startup.write_text(f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{password}';\n", encoding="ascii")
    server = subprocess.Popen(
        [*base_args, "--bind-address=127.0.0.1", f"--port={port}",
         f"--init-file={startup}", "--console"],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise RuntimeError("La instancia temporal de MySQL terminó prematuramente.")
            try:
                connection = MySQLdb.connect(host="127.0.0.1", port=port, user="root", passwd=password)
            except MySQLdb.OperationalError:
                time.sleep(1)
            else:
                break
        else:
            raise RuntimeError("La instancia temporal de MySQL no quedó disponible.")
        try:
            startup.unlink()
            print(f"Instancia aislada: MySQL {connection.get_server_info()}", flush=True)
            env = {**os.environ, "DB_HOST": "127.0.0.1", "DB_PORT": str(port),
                   "DB_USER": "root", "DB_PASSWORD": password, "DB_SSL": "False",
                   "DB_NAME": "hephys_hep10", "PYTHONIOENCODING": "utf-8"}
            subprocess.run(
                [sys.executable, "manage.py", "test", *TESTS, "--noinput", "--verbosity", "2"],
                env=env, cwd=WORKSPACE.parent, check=True,
            )
        finally:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SHUTDOWN")
            finally:
                connection.close()
    finally:
        try:
            server.wait(timeout=15)
        except subprocess.TimeoutExpired:
            server.terminate()
            server.wait(timeout=10)


with tempfile.TemporaryDirectory(prefix="hep10_mysql_", dir=WORKSPACE) as tmp:
    directory = Path(tmp).resolve()
    assert directory.parent == WORKSPACE
    run(directory)
