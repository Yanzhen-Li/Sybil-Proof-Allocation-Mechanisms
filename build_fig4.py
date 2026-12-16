"""Optional pdfLaTeX build for Figure 4 using the notebook's thresholds."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAYOUT = ROOT / "src" / "layout"


def regimes(low, high, path):
    """Typeset the schematic from the computed thresholds with pdfLaTeX."""
    tikz = (
        (LAYOUT / "pne-regimes.tikz")
        .read_text()
        .replace("@LOW@", f"{low:.5f}")
        .replace("@HIGH@", f"{high:.5f}")
    )
    with tempfile.TemporaryDirectory() as tmp:
        tex = Path(tmp) / "regimes.tex"
        tex.write_text(
            r"""\documentclass[border=2pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{tikz}
\usetikzlibrary{decorations.pathreplacing,arrows.meta}
\begin{document}
"""
            + tikz
            + r"\end{document}"
        )
        result = subprocess.run(
            ["pdflatex", "-halt-on-error", "-interaction=nonstopmode", tex.name],
            cwd=tmp,
            check=False,
            stdout=subprocess.PIPE,
            env=dict(os.environ, SOURCE_DATE_EPOCH="1704067200"),
        )
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors="replace")[-1600:])
        path.write_bytes(tex.with_suffix(".pdf").read_bytes())


def main():
    results = ROOT / "results" / "numerical_examples.json"
    if not results.is_file():
        raise SystemExit("Run python run.py first to calculate the thresholds.")
    if shutil.which("pdflatex") is None:
        raise SystemExit("Rebuilding Figure 4 requires pdflatex on PATH.")
    values = json.loads(results.read_text(encoding="utf-8"))
    output = ROOT / "figures" / "fig4_pne_regimes.pdf"
    output.parent.mkdir(exist_ok=True)
    regimes(values["eta_out"], values["eta_all"], output)
    print(f"Updated {output.name}")


if __name__ == "__main__":
    main()
