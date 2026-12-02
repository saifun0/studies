"""Копии отчётов 4-9 для участников команды (меняется только ФИО и имена файлов).

Ноутбуки не пересчитываются: берутся выполненные отчёты автора, в титульной ячейке меняется ФИО,
затем заново экспортируются HTML и PDF. Документы занятия 9 собираются генераторами с данными участника.

Запуск из папки "6. teamwork":
    .venv\\Scripts\\python.exe tools\\make_team_copies.py <NODE_PATH> <путь к apply_theme.js>
Результат: team/<Фамилия>/lab4 ... lab9 (рабочие копии) и сдача/<Фамилия>/ - только файлы для сдачи,
для участников команды ещё и архив сдача/<Фамилия>_НИР_занятия4-9_вариант8.zip. Обе папки исключены из Git.
"""
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import nbformat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_notebook import export  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AUTHOR_FULL, AUTHOR_SURNAME = "Гаджиев Магомед Исламович", "Гаджиев"
AUTHOR_GROUP = "ПИЖ-б-о-25-2(2)"
# Список участников лежит в tools/team.json (исключён из Git, чужие ФИО не публикуем).
# Формат: [{"full", "short", "spoken", "surname", "group"}, ...]
TEAM = json.loads((Path(__file__).resolve().parent / "team.json").read_text(encoding="utf-8"))
DATA_FILES = {4: ["sync_hcsr04_lm35.csv", "hcsr04_distance.csv", "lm35_temperature.csv", "realtime.gif", "measurements.db"],
              6: ["lm35_drift.csv"], 8: ["luminescence_spectrum.csv"]}


def copy_notebooks(st, dest_root):
    for n in range(4, 9):
        src = ROOT / f"lab{n}" / f"{AUTHOR_SURNAME}_НИР_занятие{n}_вариант8.ipynb"
        nb = nbformat.read(src, as_version=4)
        replaced = 0
        for cell in nb.cells:
            if cell.cell_type == "markdown" and AUTHOR_FULL in cell.source:
                cell.source = cell.source.replace(AUTHOR_FULL, st["full"])
                old_group = f"студент группы {AUTHOR_GROUP},"
                assert old_group in cell.source, f"lab{n}: группа не найдена на титуле"
                cell.source = cell.source.replace(old_group, f"студент группы {st['group']},")
                replaced += 1
        text = nbformat.writes(nb)
        assert replaced == 1, f"lab{n}: ФИО найдено в {replaced} ячейках"
        assert AUTHOR_SURNAME not in text, f"lab{n}: фамилия автора осталась в ноутбуке"
        dest = dest_root / f"lab{n}"
        dest.mkdir(parents=True, exist_ok=True)
        stem = f"{st['surname']}_НИР_занятие{n}_вариант8"
        nbformat.write(nb, dest / f"{stem}.ipynb")
        for name in DATA_FILES.get(n, []):
            shutil.copy2(ROOT / f"lab{n}" / name, dest / name)
        export(nb, dest, stem)


def build_lab9(st, dest_root, node_path, apply_theme):
    dest = dest_root / "lab9"
    dest.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "NODE_PATH": node_path, "OUT_DIR": str(dest), "STUDENT_FULL": st["full"],
           "STUDENT_SHORT": st["short"], "STUDENT_SPOKEN": st["spoken"], "STUDENT_SURNAME": st["surname"],
           "STUDENT_GROUP": st["group"]}
    subprocess.run(["node", str(ROOT / "tools" / "lab9_article.js")], env=env, check=True)
    subprocess.run(["node", str(ROOT / "tools" / "lab9_slides.js"), apply_theme], env=env, check=True)
    stem = f"{st['surname']}_НИР_занятие9_вариант8"
    files = [f"{stem}_статья.docx", f"{stem}_презентация.pptx", f"{stem}_выступление.docx"]
    with zipfile.ZipFile(dest / f"{stem}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(dest / f, f)
    # Проверка: в документах не осталось фамилии автора
    for f in files:
        with zipfile.ZipFile(dest / f) as z:
            for name in z.namelist():
                if name.endswith(".xml"):
                    xml = z.read(name).decode("utf-8")
                    assert AUTHOR_SURNAME not in xml and "Исламович" not in xml, f"{f}/{name}: осталось ФИО автора"
                    if name in ("word/document.xml", "ppt/slides/slide1.xml"):
                        assert st["surname"] in xml, f"{f}/{name}: нет фамилии участника"
                        assert st["group"] in xml, f"{f}/{name}: нет группы участника"


def package(surname, src_root, make_zip):
    """Папка «что сдавать»: по каждому занятию .ipynb + .pdf (в 4-м ещё CSV и GIF), в 9-м - ZIP из методички."""
    dest = ROOT / "сдача" / surname
    if dest.exists():
        shutil.rmtree(dest)
    for n in range(4, 9):
        lab_dir = dest / f"Занятие_{n}"
        lab_dir.mkdir(parents=True)
        stem = f"{surname}_НИР_занятие{n}_вариант8"
        names = [f"{stem}.ipynb", f"{stem}.pdf"] + (["sync_hcsr04_lm35.csv", "realtime.gif"] if n == 4 else [])
        for name in names:
            shutil.copy2(src_root / f"lab{n}" / name, lab_dir / name)
    (dest / "Занятие_9").mkdir()
    shutil.copy2(src_root / "lab9" / f"{surname}_НИР_занятие9_вариант8.zip", dest / "Занятие_9")
    if make_zip:
        archive = ROOT / "сдача" / f"{surname}_НИР_занятия4-9_вариант8.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(dest.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(dest.parent))
        print("Архив:", archive.name)


def main():
    node_path, apply_theme = sys.argv[1], sys.argv[2]
    for st in TEAM:
        dest_root = ROOT / "team" / st["surname"]
        copy_notebooks(st, dest_root)
        build_lab9(st, dest_root, node_path, apply_theme)
        print(f"Готово: {st['full']}, {st['group']} -> {dest_root}")
    package(AUTHOR_SURNAME, ROOT, make_zip=False)
    for st in TEAM:
        package(st["surname"], ROOT / "team" / st["surname"], make_zip=True)


if __name__ == "__main__":
    main()
