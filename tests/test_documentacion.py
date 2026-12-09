"""Pruebas de la documentación de trazabilidad del tablero."""

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

BASE_DIR = Path(settings.BASE_DIR)


class DocumentacionTests(SimpleTestCase):
    def test_existe_el_documento_de_trazabilidad(self):
        self.assertTrue((BASE_DIR / "TABLERO.md").is_file())

    def test_el_tablero_cubre_todas_las_tarjetas(self):
        texto = (BASE_DIR / "TABLERO.md").read_text(encoding="utf-8")
        faltantes = [
            f"HEP-{numero:02d}"
            for numero in range(1, 25)
            if f"| [HEP-{numero:02d}](https://trello.com/c/" not in texto
        ]
        self.assertEqual(
            faltantes,
            [],
            "Faltan tarjetas en TABLERO.md: " + ", ".join(faltantes),
        )

    def test_el_readme_enlaza_el_tablero(self):
        readme = (BASE_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("[`TABLERO.md`](TABLERO.md)", readme)
