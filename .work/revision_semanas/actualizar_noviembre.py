from html import escape
from pathlib import Path
import shutil
from zipfile import ZipFile

from docx import Document

WORK = Path(__file__).resolve().parent
OUTPUT = WORK.parents[1] / "outputs" / "Semanas corregidas"
BACKUP = WORK / "respaldo-14-noviembre"
UPDATES = {
    "Semana 1 y 2.docx": {
        25: "Al 14 de noviembre de 2026, HEP-01 figura en Agosto en Trello. Queda por vincular el diagnóstico, la fuente comparada y la versión de código revisada.",
    },
    "Semana 3 y 4.docx": {
        46: "Al 14 de noviembre de 2026, HEP-02 figura en Septiembre y HEP-09 en Terminados. El proyecto incluye el panel de Inglés y el flujo de Traspaso. HEP-10, HEP-12, HEP-13 y HEP-15 siguen en Tareas.",
    },
    "Semana 5 y 6.docx": {
        12: "Al 14 de noviembre de 2026, HEP-03 figura en Septiembre. Queda por vincular las historias y casos de abuso con su evidencia. La usabilidad y la medición de tiempos corresponden a HEP-21 y HEP-22.",
    },
    "Semana 8.docx": {
        21: "Al 14 de noviembre de 2026, HEP-05 figura en Terminados. Las 106 pruebas en MySQL son evidencia posterior a este periodo e incluyen operaciones ORM y rollback.",
    },
    "Semana 9 y 10.docx": {
        51: "Al 14 de noviembre de 2026, HEP-06 figura en Terminados. La base local tiene 21 tablas InnoDB. Las migraciones 0004 y 0005 incorporaron después los comprobantes de Inglés y el esquema de Traspaso.",
    },
    "Semana 12.docx": {
        5: "El periodo planificado es del 26 al 30 de octubre de 2026. Los siguientes componentes corresponden a la arquitectura revisada en HEP-08.",
        50: "Al 14 de noviembre de 2026, HEP-08 figura en Terminados con 8 de 8 verificaciones marcadas. Las 36 pruebas de la tarjeta pasaron el 10 de noviembre en MySQL. El 14 de noviembre pasaron las 106 pruebas del proyecto.",
    },
}

BACKUP.mkdir(exist_ok=True)
for filename, updates in UPDATES.items():
    target = OUTPUT / filename
    original = BACKUP / filename
    if not original.exists():
        shutil.copy2(target, original)
    doc = Document(original)
    headings = [
        index for index, paragraph in enumerate(doc.paragraphs)
        if paragraph.text == "Actualización técnica al 9 de noviembre de 2026"
    ]
    assert len(headings) == 1, filename
    updates = {**updates, headings[0]: "Actualización técnica al 14 de noviembre de 2026"}
    candidate = WORK / filename
    with ZipFile(original) as before, ZipFile(candidate, "w") as after:
        for part in before.infolist():
            data = before.read(part.filename)
            if part.filename == "word/document.xml":
                xml = data.decode("utf-8")
                for index, replacement in updates.items():
                    runs = [run.text for run in doc.paragraphs[index].runs if run.text]
                    assert len(runs) == 1, (filename, index)
                    previous = escape(runs[0])
                    assert xml.count(previous) == 1, (filename, index)
                    xml = xml.replace(previous, escape(replacement), 1)
                data = xml.encode("utf-8")
            after.writestr(part, data)
    with ZipFile(original) as before, ZipFile(candidate) as after:
        assert after.testzip() is None
        assert before.namelist() == after.namelist()
        changed = [name for name in before.namelist() if before.read(name) != after.read(name)]
        assert changed == ["word/document.xml"], (filename, changed)
    revised = Document(candidate)
    assert len(doc.paragraphs) == len(revised.paragraphs)
    for index, paragraph in enumerate(revised.paragraphs):
        assert paragraph.text == updates.get(index, doc.paragraphs[index].text)
    shutil.copyfile(candidate, target)
    print(f"{filename}: {len(updates)} párrafo(s) actualizado(s)")
