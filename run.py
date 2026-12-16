"""Run the notebook from a fresh kernel and save its output."""

import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

NOTEBOOK = Path(__file__).with_name("figures_and_examples.ipynb")


def main():
    os.chdir(NOTEBOOK.resolve().parent)
    os.environ["PATH"] = (
        str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    )
    book = nbformat.read(NOTEBOOK, as_version=4)
    for cell in book.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    client = NotebookClient(
        book, timeout=240, kernel_name="python3", record_timing=False
    )
    client.execute()
    nbformat.write(book, NOTEBOOK)
    print(f"Updated {NOTEBOOK.name}, Figures 1–3 and results/.")


if __name__ == "__main__":
    main()
