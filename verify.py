"""Compare the saved results with the camera-ready PDF."""

import argparse
import csv
import json
import re
from pathlib import Path

import pymupdf

RESULTS = Path(__file__).resolve().parent / "results"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def compare(label, calculated, printed):
    if calculated != printed:
        raise ValueError(f"{label}: calculated {calculated}, paper shows {printed}")


def verify(paper):
    with pymupdf.open(paper) as doc:
        if (
            len(doc) != 47
            or "Sybil-Proof Allocation Mechanisms" not in doc[0].get_text()
        ):
            raise ValueError("Use the 47-page camera-ready PDF.")
        pages = {number: doc[number - 1].get_text() for number in (29, 30, 32, 33, 43)}

    thresholds = rows("capacity_thresholds.csv")
    # The m=3 crossing is in the paragraph immediately before the table.
    crossing = re.findall(r"approximately\s+(\d+\.\d{11})", pages[29])
    compare("p. 29", [f"{float(thresholds[0]['alpha_star']):.11f}"], crossing)
    published = re.findall(r"\b(\d+)\s+(\d+\.\d{8})\s+(\d+\.\d{8})\b", pages[30])
    if not published:
        raise ValueError("Could not extract the crossings on page 30.")
    for row, ref in zip(thresholds[1:], published, strict=True):
        calculated = (
            row["m"],
            f"{float(row['alpha_star']):.8f}",
            f"{float(row['kappa_star']):.8f}",
        )
        compare("p. 30", calculated, ref)
    print(f"Capacity crossings checked: {len(thresholds)}")

    table = pages[43].split("Notes.")[0]
    published = re.findall(
        r"\b(\d+)\s+"
        + r"(\d+\.\d{5})\s+" * 2
        + r"(\d+\.\d{3})\s+" * 2
        + r"(\d+\.\d{3})\b",
        table,
    )
    if not published:
        raise ValueError("Could not extract Table 2 on page 43.")
    for row, ref in zip(rows("finite_market_capture.csv"), published, strict=True):
        calculated = (
            row["m"],
            f"{float(row['alpha']):.5f}",
            f"{float(row['kappa']):.5f}",
            f"{100 * float(row['chi_T']):.3f}",
            f"{100 * float(row['chi']):.3f}",
            f"{float(row['gain_percentage_points']):.3f}",
        )
        compare("Table 2", calculated, ref)
    print(f"Table 2 rows checked: {len(published)}")

    data = json.loads((RESULTS / "numerical_examples.json").read_text())
    # The interval in the text is truncated with ellipses. Figure 4 rounds.
    limits = (data["eta_out"], data["eta_all"])
    compare(
        "p. 32 interval",
        [f"{x:.15f}"[:12] for x in limits],
        re.findall(r"\b0\.\d{10}\b", pages[32]),
    )
    compare(
        "Figure 4",
        [f"{x:.5f}" for x in limits],
        re.findall(r"≈\s*(0\.\d{5})\b", pages[32]),
    )
    first, second, _ = data["multiplicity"]
    example = data["non_top"]
    calculated = (
        first["ratio"],
        second["lam"],
        second["ratio"],
        example["values"][0],
        example["values"][2],
        example["theta"],
    )
    printed = re.findall(r"≈\s*(\d+\.\d+)", pages[33])
    for value, ref in zip(calculated, printed, strict=True):
        digits = len(ref.split(".")[1])
        compare("p. 33", f"{value:.{digits}f}", ref)
    print("Interval endpoints, Figure 4 labels and Appendix C decimals checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path, help="Path to the camera-ready PDF")
    verify(parser.parse_args().paper)
