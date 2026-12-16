"""Equal-value equilibrium and capture on the minimum-safe frontier."""

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
from scipy.optimize import brentq, minimize_scalar

M_VALUES = (3, 5, 10, 20, 30, 50, 100, 300, 1000)
CURVE_POPULATIONS = (3, 5, 10, 30, 100)
EPSILON = 0.2
LN2 = math.log(2)


def minimum_safe_kappa(alpha):
    return math.expm1(LN2 / alpha)


def q_star(alpha, kappa):
    t = kappa * (alpha - 1)
    return t / (1 + t)


def design(m, epsilon):
    """Unique minimum-safe parameter pair at the specified support slack.

    m >= 3 ensures every epsilon in [0, 1] is available with finite alpha.
    At epsilon=1, return the proportional all-pay endpoint (1,1).
    """
    if m < 3 or not 0 <= epsilon <= 1:
        raise ValueError("This construction uses m >= 3 and 0 <= epsilon <= 1.")
    if epsilon == 1:
        return 1.0, 1.0
    target = (1 - epsilon) / (m - 1 + epsilon)
    # Solve for alpha-1 directly to retain accuracy near the Tullock endpoint.
    f = lambda delta: delta * minimum_safe_kappa(1 + delta) - target
    upper = 1.0
    while f(upper) < 0:
        upper *= 2
    alpha = 1 + brentq(f, 0.0, upper, xtol=2e-16, rtol=1e-14)
    return alpha, minimum_safe_kappa(alpha)


def capture(m, alpha, kappa):
    A = 1 + kappa * (m - 1)
    return alpha * (m - 1) * A / (m * A + alpha * (1 - kappa) * (m - 1))


def symmetric_bid(m, alpha, kappa):
    """Symmetric bid with common value normalized to v=1."""
    x = 1 / m
    D = kappa + (1 - kappa) * x * (1 + alpha * (1 - x))
    return alpha * x * (1 - x) / D


def check_equilibrium(m, alpha, kappa, epsilon):
    """Estimate the largest gain from a unilateral bid deviation for v=1."""
    b = symmetric_bid(m, alpha, kappa)

    def utility(z):
        if z == 0:
            return 0.0
        ratio = (z / b) ** alpha
        x = ratio / (ratio + m - 1)
        return x - (kappa + (1 - kappa) * x) * z

    assert abs(1 - m * q_star(alpha, kappa) - epsilon) < 2e-12
    assert abs(kappa - minimum_safe_kappa(alpha)) < 2e-12
    chi = capture(m, alpha, kappa)
    assert abs(m * (kappa + (1 - kappa) / m) * b - chi) < 2e-12
    assert abs(m * utility(b) - (1 - chi)) < 2e-12
    # Bids >= 1/kappa have nonpositive utility, hence cannot be better.
    grid = np.unique(np.r_[0, b, np.geomspace(b * 1e-7, 1 / kappa, 1200)])
    utilities = np.array([utility(z) for z in grid])
    best = int(np.argmax(utilities))
    maximum = max(utilities)
    if 0 < best < len(grid) - 1:
        result = minimize_scalar(
            lambda z: -utility(z),
            method="bounded",
            bounds=(grid[best - 1], grid[best + 1]),
            options={"xatol": 1e-14},
        )
        maximum = max(maximum, -result.fun)
    assert maximum <= utility(b) + 2e-10
    return max(0.0, float(maximum - utility(b)))


def frontier_point(m, epsilon):
    """Calibrate the minimum-safe design for m actors at a given slack."""
    a, k = design(m, epsilon)
    chi = capture(m, a, k)
    base = 1 - 1 / m
    assert abs(1 - m * q_star(a, k) - epsilon) < 2e-12
    assert -2e-12 <= chi - base <= 1 / m + 2e-12
    return {
        "m": m,
        "epsilon": epsilon,
        "alpha": a,
        "kappa": k,
        "chi": chi,
        "chi_T": base,
        "gain_pp": 100 * (chi - base),
    }


def make_records(population):
    """Select Table 2 populations from panel (b) and test their bids."""
    by_m = {point["m"]: point for point in population}
    rows = []
    for m in M_VALUES:
        point = by_m[m]
        a, k = point["alpha"], point["kappa"]
        deviation_gain = check_equilibrium(m, a, k, point["epsilon"])
        for e in (0.0, 1.0):
            endpoint = frontier_point(m, e)
            check_equilibrium(m, endpoint["alpha"], endpoint["kappa"], e)
            assert abs(endpoint["chi"] - (1 if e == 0 else point["chi_T"])) < 2e-12
        rows.append(
            {
                "m": m,
                "hhi": 1 / m,
                "epsilon": point["epsilon"],
                "alpha": a,
                "kappa": k,
                "q_star": q_star(a, k),
                "chi": point["chi"],
                "chi_T": point["chi_T"],
                "gain_percentage_points": point["gain_pp"],
                "bid_over_v": symmetric_bid(m, a, k),
                "maximum_numerical_deviation_gain": deviation_gain,
            }
        )
    return rows


def make_figure(rows, slack_curves, population, triangle, path):
    """Plot capture gains against slack and capture rates against population size."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["STIXGeneral"],
            "font.size": 8,
            "mathtext.fontset": "stix",
            "axes.labelsize": 8,
            "axes.titlesize": 8,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "axes.linewidth": 0.55,
            "lines.linewidth": 0.9,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "xtick.major.size": 2.8,
            "ytick.major.size": 2.8,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "path",
            "savefig.facecolor": "white",
            "text.color": "#171717",
            "axes.labelcolor": "#171717",
        }
    )
    blue, teal, gray = "#245E90", "#008477", "#888888"
    fig, (slack_ax, population_ax) = plt.subplots(
        1, 2, figsize=(122 / 25.4, 62 / 25.4), gridspec_kw={"width_ratios": [1.0, 1.06]}
    )
    fig.subplots_adjust(left=0.090, right=0.985, bottom=0.18, top=0.91, wspace=0.35)

    for axis in (population_ax, slack_ax):
        axis.spines[["top", "right"]].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#D8DFE3", lw=0.35, alpha=0.55)

    # Panel (b) holds slack fixed at EPSILON.
    m_grid = [p["m"] for p in population]
    chi_grid = [p["chi"] for p in population]
    base_grid = [p["chi_T"] for p in population]
    gain_pp = np.array([p["gain_pp"] for p in population])
    assert np.all(gain_pp > 0)
    selected = {r["m"]: r for r in rows}
    population_ax.set_xscale("log")
    population_ax.axhline(1, color=gray, ls=(0, (3.5, 2.5)), lw=0.75, zorder=1)
    population_ax.plot(m_grid, base_grid, color=blue, lw=0.9, zorder=2)
    population_ax.plot(m_grid, chi_grid, color=teal, lw=1.05, zorder=3)
    for r in rows:
        population_ax.plot(
            [r["m"], r["m"]],
            [r["chi_T"], r["chi"]],
            color=teal,
            alpha=0.45,
            lw=0.65,
            zorder=2,
        )
    population_ax.plot(
        [r["m"] for r in rows],
        [r["chi_T"] for r in rows],
        linestyle="none",
        marker="o",
        color=blue,
        ms=2.8,
        mfc="white",
        mew=0.65,
        zorder=4,
    )
    population_ax.plot(
        [r["m"] for r in rows],
        [r["chi"] for r in rows],
        linestyle="none",
        marker="s",
        color=teal,
        ms=2.4,
        mew=0,
        zorder=4,
    )
    population_ax.set_xlim(2.65, 1250)
    population_ax.set_ylim(0.63, 1.035)
    population_ax.set_yticks([0.65, 0.7, 0.8, 0.9, 1.0])
    population_ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    population_ax.set_xticks(
        [3, 10, 30, 100, 300, 1000], ["3", "10", "30", "100", "300", "1000"]
    )
    population_ax.minorticks_off()
    population_ax.set_ylabel(r"Protocol capture $\chi$", labelpad=4)
    population_ax.set_xlabel(r"Target population $m$ (log scale)", labelpad=5)
    population_ax.set_title(
        "(b) Matched population and concentration", loc="center", pad=6
    )
    population_ax.text(
        0.975,
        1.005,
        r"$\chi=1$",
        transform=population_ax.get_yaxis_transform(),
        ha="right",
        va="bottom",
        fontsize=7.0,
        color="#686868",
    )

    # The inset shows the gain in percentage points on log scales.
    inset = population_ax.inset_axes([0.44, 0.16, 0.535, 0.34])
    inset.set_xscale("log")
    inset.set_yscale("log")
    inset.plot(m_grid, gain_pp, color=teal, lw=0.85)
    inset.plot(
        [r["m"] for r in rows if r["m"] >= 10],
        [r["gain_percentage_points"] for r in rows if r["m"] >= 10],
        linestyle="none",
        marker="s",
        ms=2,
        color=teal,
        mew=0,
    )
    inset.set_xlim(8, 1250)
    inset.set_ylim(0.05, 12)
    inset.set_xticks([10, 100, 1000], ["10", "100", "1000"])
    inset.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
    inset.minorticks_off()
    inset.tick_params(labelsize=6.5, length=2, pad=1.4, width=0.45)
    inset.set_title(r"Gain at $\varepsilon_m=0.2$ (pp)", fontsize=7, pad=3)
    inset.set_xlabel(r"$m$", fontsize=6.5, labelpad=1)
    for spine in inset.spines.values():
        spine.set_color("#939A9E")
        spine.set_linewidth(0.45)

    # Panel (a) holds m fixed along each curve.
    styles = [
        (teal, "-"),
        (blue, (0, (5, 2))),
        ("#8060A5", (0, (2.7, 1.5))),
        ("#D27038", (0, (4, 1.5, 1, 1.5))),
        ("#B34F88", (0, (1, 1.4))),
    ]
    slack_ax.axvline(EPSILON, color=teal, lw=0.65, alpha=0.65, ls=(0, (1, 2.3)))
    slack_ax.text(
        EPSILON + 0.018,
        34.0,
        r"$\varepsilon_m=0.2$",
        color=teal,
        ha="left",
        va="top",
        fontsize=7.0,
    )
    for (m, curve), (color, style) in zip(slack_curves.items(), styles, strict=True):
        eps = [p["epsilon"] for p in curve]
        gains = [p["gain_pp"] for p in curve]
        assert np.all(np.diff(gains) < 0)
        slack_ax.plot(eps, gains, color=color, ls=style, lw=1.0, label=rf"$m={m}$")
        slack_ax.plot(
            selected[m]["epsilon"],
            selected[m]["gain_percentage_points"],
            marker="s",
            ms=2.8,
            color=color,
            mew=0,
            zorder=4,
        )
    triangle_eps, triangle_gain = triangle["epsilon"], triangle["gain_pp"]
    slack_ax.plot(
        triangle_eps,
        triangle_gain,
        marker="^",
        ms=4.8,
        color="#B87812",
        mew=0.4,
        mec="#815509",
        zorder=5,
    )
    slack_ax.annotate(
        "3-actor example",
        xy=(triangle_eps, triangle_gain),
        xytext=(0.30, 28.0),
        ha="left",
        va="center",
        fontsize=6.8,
        color="#8E6113",
        arrowprops={"arrowstyle": "-", "color": "#9D772E", "lw": 0.55},
        linespacing=1.12,
    )
    endpoint = slack_curves[CURVE_POPULATIONS[0]][-1]
    slack_ax.plot(
        endpoint["epsilon"],
        endpoint["gain_pp"],
        marker="o",
        ms=2.8,
        color=blue,
        mfc="white",
        mew=0.65,
        zorder=5,
    )
    slack_ax.set_xlim(-0.03, 1.035)
    slack_ax.set_ylim(-1.0, 35.5)
    slack_ax.set_xticks([0, 0.2, 0.5, 1], ["0", "0.2", "0.5", "1"])
    slack_ax.set_yticks([0, 10, 20, 30])
    slack_ax.set_xlabel(r"Participation slack $\varepsilon_m=1-mq_*$", labelpad=5)
    slack_ax.set_ylabel(r"Capture gain $\chi_m-\chi_m^T$ (pp)", labelpad=4)
    slack_ax.set_title("(a) Capture gain vs. participation slack", loc="center", pad=6)
    slack_ax.legend(
        loc="upper right",
        frameon=False,
        fontsize=6.8,
        handlelength=1.6,
        handletextpad=0.5,
        labelspacing=0.27,
        borderpad=0.1,
    )

    handles = [
        Line2D(
            [], [], color=teal, marker="s", ms=3.0, mew=0, lw=0.9, label="Minimum-safe"
        ),
        Line2D(
            [],
            [],
            color=blue,
            marker="o",
            mfc="white",
            mew=0.8,
            ms=3.6,
            lw=0.9,
            label="Tullock",
        ),
    ]
    population_ax.legend(
        handles=handles,
        frameon=False,
        loc="upper right",
        bbox_to_anchor=(0.985, 0.845),
        fontsize=7.1,
        handlelength=1.8,
        handletextpad=0.5,
        labelspacing=0.32,
        borderpad=0.1,
        borderaxespad=0.2,
    )

    fig.savefig(
        path,
        metadata={
            "CreationDate": None,
            "Title": "Protocol capture in finite target populations",
        },
    )
    plt.close(fig)
