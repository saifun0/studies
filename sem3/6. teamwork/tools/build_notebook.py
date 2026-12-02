"""Сборка отчёта-ноутбука из исходника с маркерами ячеек.

Исходник (tools/labN_src.py) - обычный Python-файл, разбитый на ячейки:
    # %% [markdown]   - начало markdown-ячейки (строки текста начинаются с "# ")
    # %%              - начало ячейки с кодом

Шаги: исходник -> .ipynb -> выполнение (nbclient) -> HTML (nbconvert) -> PDF (Chrome headless).

Запуск из папки "6. teamwork":
    .venv\\Scripts\\python.exe tools\\build_notebook.py tools\\lab4_src.py lab4 Гаджиев_НИР_занятие4_вариант8
"""
import os
import subprocess
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def parse_cells(text):
    """Разбивает исходник на список (тип, текст) по маркерам # %%."""
    cells = []
    kind, buf = None, []

    def flush():
        if kind is None:
            return
        body = "\n".join(buf).strip("\n")
        if kind == "markdown":
            lines = []
            for line in body.splitlines():
                if line.startswith("# "):
                    lines.append(line[2:])
                elif line.strip() == "#":
                    lines.append("")
                else:
                    lines.append(line)
            body = "\n".join(lines)
        if body.strip():
            cells.append((kind, body))

    for line in text.splitlines():
        if line.startswith("# %% [markdown]"):
            flush()
            kind, buf = "markdown", []
        elif line.startswith("# %%"):
            flush()
            kind, buf = "code", []
        else:
            buf.append(line)
    flush()
    return cells


def main():
    export_only = "--export-only" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--export-only"]
    src, workdir, stem = Path(args[0]), Path(args[1]).resolve(), args[2]
    workdir.mkdir(exist_ok=True)
    ipynb = workdir / f"{stem}.ipynb"
    if export_only:
        export(nbformat.read(ipynb, as_version=4), workdir, stem)
        return
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    for kind, body in parse_cells(src.read_text(encoding="utf-8")):
        if kind == "markdown":
            nb.cells.append(nbformat.v4.new_markdown_cell(body))
        else:
            nb.cells.append(nbformat.v4.new_code_cell(body))

    # Выполнение ноутбука в папке занятия (относительные пути к CSV и БД)
    client = NotebookClient(nb, timeout=900, kernel_name="python3",
                            resources={"metadata": {"path": str(workdir)}})
    client.execute()

    nbformat.write(nb, ipynb)
    print("ipynb:", ipynb)
    export(nb, workdir, stem)


def export(nb, workdir, stem):
    """HTML и PDF из выполненного ноутбука."""

    # HTML для печати: без кнопок/промптов, картинки встроены
    exporter = HTMLExporter(template_name="classic")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    html, _ = exporter.from_notebook_node(nb)
    style = """
<style>
  body { font-family: 'Times New Roman', serif; font-size: 12pt; background: white; }
  #notebook, #notebook-container, .container { width: 100% !important; max-width: 100% !important;
      padding: 0 !important; margin: 0 !important; box-shadow: none !important; }
  div.prompt, div.input_prompt, div.output_prompt { display: none !important; }
  div.inner_cell, div.output_subarea { max-width: 100% !important; padding: 0 !important;
      overflow: visible !important; flex: 1 1 auto; }
  div.output_scroll, div.output_area, div.output_wrapper { overflow: visible !important; height: auto !important;
      box-shadow: none !important; }
  div.text_cell_render { font-family: 'Times New Roman', serif; font-size: 12pt; line-height: 1.4;
      padding: 0.2em 0 !important; text-align: justify; }
  div.text_cell_render h2 { margin-top: 0.8em; }
  div.input_area pre, div.output_area pre { font-size: 8.5pt; white-space: pre-wrap; word-break: break-word; }
  div.output_area img { max-width: 100%; }
  .rendered_html table { font-size: 9pt; margin-left: 0 !important; table-layout: auto; }
  .rendered_html th, .rendered_html td { padding: 2px 5px !important; }
  div.text_cell_render table { font-size: 10.5pt; }
  @page { size: A4; margin: 15mm 15mm 15mm 15mm; }
  div.output_png, img { page-break-inside: avoid; }
  h2, h3 { page-break-after: avoid; }
  .title-page { page-break-after: always; padding-top: 10mm; }
  .title-page p { text-align: center !important; text-indent: 0 !important; }
  .title-page .signed { margin-left: 52%; text-align: left !important; }
  .title-page .signed p { margin-left: 0; text-align: left !important; }
</style>
"""
    html = html.replace("</head>", style + "</head>")
    html_path = workdir / f"{stem}.html"
    html_path.write_text(html, encoding="utf-8")
    print("html:", html_path)

    chrome = next((p for p in CHROME_PATHS if os.path.exists(p)), None)
    if chrome is None:
        print("Chrome/Edge не найден, PDF не создан")
        return
    pdf_path = workdir / f"{stem}.pdf"
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--virtual-time-budget=15000", f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ], check=True, capture_output=True)
    print("pdf:", pdf_path)


if __name__ == "__main__":
    main()
