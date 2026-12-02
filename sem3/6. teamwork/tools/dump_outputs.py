"""Печать текстовых выводов выполненного ноутбука (без картинок) для проверки результатов."""
import sys

import nbformat

nb = nbformat.read(sys.argv[1], as_version=4)
for i, cell in enumerate(nb.cells):
    if cell.cell_type != "code":
        continue
    for out in cell.get("outputs", []):
        if out.output_type == "stream":
            text = out.text
        elif out.output_type in ("execute_result", "display_data"):
            data = out.get("data", {})
            if "text/plain" in data and "image/png" not in data:
                text = data["text/plain"]
            elif "image/png" in data:
                text = "[image]"
            else:
                continue
        elif out.output_type == "error":
            text = f"ERROR {out.ename}: {out.evalue}"
        else:
            continue
        print(f"--- cell {i} ---")
        print(text.rstrip())
