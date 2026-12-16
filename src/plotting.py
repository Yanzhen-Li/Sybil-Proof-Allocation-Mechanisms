"""Participation capacity and three-actor equilibrium supports (Figures 1 and 3)."""

from pathlib import Path

import matplotlib as mpl
import numpy as np
import pymupdf
from matplotlib import ticker
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.path import Path as Marker

from .capacity import capacity_envelope, critical_delta, kappa_safe

LAYOUT = Path(__file__).with_name("layout")


def compose_supports(layers, path):
    """Fill named comment slots in the static axis layout."""
    with pymupdf.open(LAYOUT / "supports.pdf") as doc:
        page = doc[0]
        stream = page.read_contents()
        for key, body in layers.items():
            slot = ("% " + key + "\n").encode()
            assert stream.count(slot) == 1, key
            stream = stream.replace(slot, body.encode() + b"\n")
        doc.update_stream(page.get_contents()[0], stream)
        doc.save(path, deflate=True, no_new_id=True)


def line(x, y):
    return "\n".join(
        f"{u:.6f} {v:.6f} {'l' if i else 'm'}" for i, (u, v) in enumerate(zip(x, y))
    )


def marker(x, y, radius, shape):
    commands = []
    for coords, kind in shape.iter_segments():
        if kind == Marker.CLOSEPOLY:
            commands.append("h")
        else:
            points = coords.reshape(-1, 2) * radius + [x, y]
            commands.append(
                " ".join(f"{c:.6f}" for c in points.flat)
                + " "
                + {1: "m", 2: "l", 4: "c"}[kind]
            )
    return "\n".join(commands)


def capacity(path):
    """Figure 1. Participation capacity and the minimum-safe frontier."""
    blue, guide = "#285565", "#526975"
    with mpl.rc_context(
        {
            "font.family": "STIXGeneral",
            "mathtext.fontset": "stix",
            "font.size": 7.1,
            "axes.labelsize": 8,
            "axes.titlesize": 8.6,
            "axes.linewidth": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
        }
    ):
        fig = Figure(figsize=(4.8, 2.27), dpi=100)
        FigureCanvasAgg(fig)  # Inline contour labels use screen-space font metrics.
        left, right = [fig.add_axes([x, 0.219, 0.37, 0.645]) for x in (0.10, 0.618)]
        for ax in (left, right):
            ax.tick_params(length=2.6, width=0.5)
            ax.tick_params(which="minor", length=1.5, width=0.35)
        a = np.linspace(1, 4, 4000)
        left.fill_between(a, kappa_safe(a), 1, color="#e5eff2", lw=0)
        left.plot(a, kappa_safe(a), color=blue, lw=1.35, zorder=5)
        left.set(
            xlim=(1, 4),
            ylim=(0, 1),
            xticks=[1, 2, 3, 4],
            xlabel=r"Allocation decisiveness $\alpha$",
            ylabel=r"Loser forfeiture $\kappa$",
        )
        left.set_yticks(np.linspace(0, 1, 5), ["0", "0.25", "0.50", "0.75", "1"])
        left.set_title("(a) Safety and capacity", loc="left", pad=8)

        # On the safe side of the frontier, m q_* = 1 iff (alpha-1) kappa = 1/(m-1).
        a = np.linspace(1, 4, 1400)
        k = np.linspace(0, 1, 900)
        lam = np.ma.masked_where(k[:, None] < kappa_safe(a), k[:, None] * (a - 1))
        for m, anchor in [(5, 1.29), (3, 1.9), (2, 2.8)]:
            level = 1 / (m - 1)
            cs = left.contour(
                a,
                k,
                lam,
                levels=[level],
                colors=guide,
                linestyles="--",
                linewidths=0.75,
            )
            left.clabel(
                cs,
                manual=[(anchor, level / (anchor - 1))],
                inline_spacing=3,
                fmt=rf"$m={m}$",
                fontsize=7.8,
            )
        left.scatter(1, 1, marker="*", color=blue, s=30, clip_on=False, zorder=6)
        left.text(
            3.10, 0.825, "No PNE", color="#48555b", fontsize=8, ha="center", va="center"
        )
        left.text(
            2.86,
            0.40,
            "Sybil-proof",
            color=blue,
            fontsize=7.7,
            ha="center",
            va="center",
        )
        left.text(
            2.25, 0.14, "Sybil-vulnerable", color="#61666b", fontsize=7.6, ha="center"
        )

        # Panel (b) uses log scales on both axes.
        d = np.geomspace(0.0007, 3, 3500)
        right.loglog(d, capacity_envelope(d), lw=1.35, color=blue)
        right.set(
            xlim=(d[0], 3),
            ylim=(2, 1800),
            xlabel=r"Distance from Tullock $\alpha-1$",
            ylabel=r"Capacity envelope $\overline{M}_S$",
        )
        right.set_title("(b) Capacity on the safe frontier", loc="left", pad=8)
        right.set_xticks(
            [0.001, 0.01, 0.1, 1], [r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"$1$"]
        )
        right.set_yticks([3, 10, 100, 1000], ["3", "10", "100", "1000"])
        for axis in (right.xaxis, right.yaxis):
            axis.set_minor_locator(ticker.LogLocator(subs=[2, 5]))
            axis.set_minor_formatter(ticker.NullFormatter())
        right.grid(axis="y", color="#e5e8eb", lw=0.45)
        for m, offset in [(3, (-21, 8)), (10, (5, 3)), (100, (5, 3)), (1000, (5, -1))]:
            x = critical_delta(m)
            right.scatter(x, m, s=13, color=blue, zorder=6)
            right.annotate(
                rf"$m={m}$",
                (x, m),
                xytext=offset,
                textcoords="offset points",
                fontsize=7,
                color=blue,
            )
        fig.savefig(path, metadata={"CreationDate": None})


def supports(rows, stars, path):
    left, bottom, width, height = 44.928, 131.0257642586, 290.304, 132.9262357414
    dx, dy = width / 120, height / 120
    colors = {
        "none": (190, 104, 30),
        "123": (40, 118, 94),
        "12": (37, 95, 145),
        "12+13": (164, 172, 75),
    }
    cells = [f"q {left} {bottom} {width} {height} re W n /A2 gs 1 j 0 G"]
    # Draw in row order to preserve the vector mesh at small display sizes.
    last = None
    for row in sorted(rows, key=lambda z: (z["j"], z["i"])):
        label = row["supports"]
        if last != label:
            cells.append(" ".join(f"{c / 255:.10f}" for c in colors[label]) + " rg")
            last = label
        x = left + (row["i"] - 0.5) * dx
        y = bottom + (row["j"] - 0.5) * dy
        cells.append(line([x, x + dx, x + dx, x, x], [y, y, y + dy, y + dy, y]) + "\nf")
    dots = []
    prev_x = prev_y = 0
    for row in rows:
        if row["near_tie"]:
            x = left + width * (round(row["rho1"], 8) - 1) / 2
            y = bottom + height * (round(row["rho2"], 8) - 1) / 2
            dots.append(f"1 0 0 1 {x - prev_x:.10f} {y - prev_y:.10f} cm /M0 Do")
            prev_x, prev_y = x, y
    layers = {"cells": "\n".join(cells), "dots": "\n".join(dots)}
    for i, (r1, r2) in enumerate(stars, 1):
        layers[f"star{i}"] = marker(
            left + width * (r1 - 1) / 2,
            bottom + height * (r2 - 1) / 2,
            2.5,
            Marker.unit_regular_star(5, 0.38196601125),
        )
    compose_supports(layers, path)
