import math

import numpy as np

LOG2 = math.log(2)


def kappa_safe(alpha):
    """Sybil-proof frontier, evaluated stably using expm1."""
    a = np.asarray(alpha, dtype=float)
    if np.any(a < 1.0):
        raise ValueError("The plotted model uses alpha >= 1.")
    return np.expm1(LOG2 / a)


def capacity_envelope(delta):
    """Continuous capacity at alpha=1+delta on the safe frontier."""
    d = np.asarray(delta, dtype=float)
    if np.any(d <= 0.0):
        raise ValueError("delta = alpha-1 must be positive.")
    return 1.0 + 1.0 / (d * np.expm1(LOG2 / (1.0 + d)))


def critical_delta(m: int) -> float:
    """Solve Mbar_S(1+delta)=m by bisection, for integer m >= 3.

    There is no finite frontier intersection for m=2: the envelope
    approaches 1 + 1/log(2) > 2 as alpha tends to infinity.
    """
    if isinstance(m, bool) or int(m) != m or m < 3:
        raise ValueError("A finite intersection requires integer m >= 3.")
    target = 1.0 / (m - 1.0)

    def score(d):
        return d * math.expm1(LOG2 / (1.0 + d))

    lo, hi = 0.0, 1.0
    while score(hi) < target:
        hi *= 2.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if score(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0
