# Sybil-Proof Allocation Mechanisms for Block-Production Rights: Participation, Concentration, and MEV Capture

Yanzhen Li, Zining Wang and John Cartlidge  
Financial Cryptography and Data Security (FC 2027)

[arXiv:2612.21054](https://arxiv.org/abs/2612.21054) · [Notebook](figures_and_examples.ipynb)

## Usage

With Python 3.13, run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python run.py
```

The notebook generates Figures 1–3, calculates the thresholds in Figure 4 and writes the numerical results to [results/](results/).

## Figures and data

| Figure | Appendix | Data |
|---|---|---|
| [1. Participation capacity](figures/fig1_capacity.pdf) | B.6 | [Table 1](results/capacity_endpoints.csv), [capacity thresholds](results/capacity_thresholds.csv) |
| [2. Protocol capture](figures/fig2_capture.pdf) | E.5 | [Panel (a)](results/capture_slack.csv), [panel (b)](results/capture_population.csv), [Table 2](results/finite_market_capture.csv) |
| [3. Equilibrium supports](figures/fig3_equilibrium_supports.pdf) | C.1 | [Ordered grid](results/equilibrium_supports.csv) |
| [4. Equilibrium regimes](figures/fig4_pne_regimes.pdf) | C.2–C.3 | [Thresholds and three-actor examples](results/numerical_examples.json) |

The CSV files report capture as a fraction and gains in percentage points.
