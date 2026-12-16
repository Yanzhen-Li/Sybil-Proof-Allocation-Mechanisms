# Sybil-Proof Allocation Mechanisms for Block-Production Rights

*Participation, Concentration, and MEV Capture*  
Yanzhen Li, Zining Wang and John Cartlidge  
Financial Cryptography and Data Security (FC 2027)

[Figures and numerical examples](figures_and_examples.ipynb) contains the calculations for Figures 1–4 and Tables 1–2. It generates Figures 1–3 and computes and checks both thresholds in Figure 4.

## Running the notebook

The notebook requires only Python 3.13 and the packages in [requirements.txt](requirements.txt). It runs without LaTeX or external data.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

For an interactive session, run `jupyter lab figures_and_examples.ipynb` and execute the cells in order. Both methods write Figures 1–3 to `figures/` and the numerical results to `results/`. The included Figure 4 PDF stays unchanged.

## Figures and data

| Figure | Paper | Data |
|---|---|---|
| [1. Participation capacity](figures/fig1_capacity.pdf) | Appendix B.6 | [Table 1](results/capacity_endpoints.csv), [capacity thresholds](results/capacity_thresholds.csv) |
| [2. Protocol capture](figures/fig2_capture.pdf) | Appendix E.5 | [Panel (a)](results/capture_slack.csv), [panel (b)](results/capture_population.csv), [Table 2](results/finite_market_capture.csv) |
| [3. Equilibrium supports](figures/fig3_equilibrium_supports.pdf) | Appendix C.1 | [Ordered grid](results/equilibrium_supports.csv) |
| [4. Equilibrium regimes](figures/fig4_pne_regimes.pdf) | Appendices C.2–C.3 | [Thresholds and three-actor examples](results/numerical_examples.json) |

Table 2 reports capture as a percentage. The CSV files store it as a fraction. Gains are in percentage points throughout.

Matplotlib draws Figures 1 and 2 from the model equations. For Figure 3, the code plots the computed equilibrium regions and markers on the [original axes and legend](src/layout/supports.pdf).

## Rebuilding Figure 4 (optional)

The [Figure 4 PDF](figures/fig4_pne_regimes.pdf) is included for convenience. The notebook calculates `eta_out` and `eta_all`, checks equilibrium at both endpoints and at an interior point, and saves the thresholds in [numerical_examples.json](results/numerical_examples.json).

To redraw the diagram after running the notebook, use

```sh
python build_fig4.py
```

This separate step fills the two labels in the [TikZ template](src/layout/pne-regimes.tikz) from the saved thresholds and replaces the PDF. It requires pdfLaTeX with TikZ, the `standalone` class and T1 fonts.

## Checking the published values

With a local copy of the 47-page camera-ready paper, run the following command after the notebook.

```sh
python verify.py /path/to/FC27-525-Camera-Ready-Final.pdf
```

The script compares the saved results with the capacity crossings, Table 2 and the decimal values in Appendix C. It uses the precision printed in the paper.
