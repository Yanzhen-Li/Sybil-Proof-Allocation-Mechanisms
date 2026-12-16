"""Three-actor support and entry tests for the calibration in Appendix C."""

from itertools import combinations
from math import sqrt

KAPPA = sqrt(2) - 1
Q_MIN = KAPPA / (1 + KAPPA)
THETA = 2 * sqrt(KAPPA)
FULL = (0, 1, 2)
NEAR_TIE = 0.0035
TOLERANCE = 1e-9


def phi(x):
    return (KAPPA + (1 - KAPPA) * x * (3 - 2 * x)) / (2 * sqrt(x) * (1 - x))


def inverse(increasing, target, lower, upper):
    """Invert an increasing function on a bracket containing its target."""
    for _ in range(48):
        middle = (lower + upper) / 2
        if increasing(middle) < target:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2


def pair_ratio(y):
    return phi(y) / phi(1 - y)


def pair_candidate(v_high, v_low):
    """Return the lower share and bid scale on a sustainable ordered pair."""
    ratio = v_low / v_high
    if ratio < pair_ratio(Q_MIN) - TOLERANCE:
        return None
    y = inverse(pair_ratio, ratio, Q_MIN, 0.5)
    return y, v_low / phi(y)


def classify(values):
    """Values are ordered and scaled to v3 = 1. Return supports and tie flag."""
    supports = []
    distances = []

    def total_share(weak_share):
        base = phi(weak_share)
        return weak_share + sum(inverse(phi, v * base, Q_MIN, 1) for v in values[:2])

    if total_share(Q_MIN) <= 1 + TOLERANCE:
        weak_share = inverse(total_share, 1, Q_MIN, 1 / 3)
        supports.append(FULL)
        distances.append(abs(weak_share - Q_MIN))

    for high, low in combinations(FULL, 2):
        candidate = pair_candidate(values[high], values[low])
        if candidate is None:
            continue
        y, tau = candidate
        outsider = next(i for i in FULL if i not in (high, low))
        slack = tau * THETA - values[outsider]
        if slack >= -TOLERANCE:
            supports.append((high, low))
        distances.extend((abs(y - Q_MIN), abs(slack) / max(1, values[outsider])))

    return tuple(supports), min(distances, default=float("inf")) < NEAR_TIE


def grid():
    """Return the ordered half of the 121 by 121 grid, including the diagonal."""
    for i in range(121):
        for j in range(i + 1):
            r1, r2 = 1 + i / 60, 1 + j / 60
            supports, near = classify((r1, r2, 1))
            yield {
                "i": i,
                "j": j,
                "rho1": r1,
                "rho2": r2,
                "supports": "+".join(
                    "".join(str(actor + 1) for actor in support) for support in supports
                )
                or "none",
                "near_tie": near,
            }


def multiplicity(alpha, kappa):
    """Count equal-value equilibria for three actors at alpha > 1, kappa > 0."""
    lam = kappa * (alpha - 1)
    theta = alpha / (alpha - 1) * lam ** (1 / alpha)
    x = 0.5
    phi_half = (kappa + (1 - kappa) * x * (1 + alpha * (1 - x))) / (
        alpha * x ** (1 - 1 / alpha) * (1 - x)
    )
    ratio = theta / phi_half
    count = int(lam <= 0.5) + 3 * int(lam <= 1 and ratio >= 1 - 1e-12)
    return {"alpha": alpha, "kappa": kappa, "lam": lam, "ratio": ratio, "count": count}
