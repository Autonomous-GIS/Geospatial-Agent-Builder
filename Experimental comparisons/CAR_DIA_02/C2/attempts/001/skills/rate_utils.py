"""Small dependency-free helpers for safe descriptive transport rates."""
from math import isfinite


def safe_rate(numerator, denominator, scale=1.0):
    """Return numerator / denominator * scale, using None for invalid pairs.

    Inputs must be ordered iterables of equal length. Non-numeric/non-finite
    numerators, and non-numeric/non-finite/non-positive denominators, yield None.
    `scale` must be a finite positive number. This prevents divide-by-zero and
    signals missing results; it cannot decide whether the denominator is valid
    for the analysis or stabilize sparse counts.
    """
    try:
        scale = float(scale)
    except (TypeError, ValueError) as exc:
        raise ValueError("scale must be a finite positive number") from exc
    if not isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a finite positive number")

    try:
        nums, dens = list(numerator), list(denominator)
    except TypeError as exc:
        raise ValueError("numerator and denominator must be iterables") from exc
    if len(nums) != len(dens):
        raise ValueError("numerator and denominator must have equal length")

    rates = []
    for n, d in zip(nums, dens):
        try:
            n, d = float(n), float(d)
        except (TypeError, ValueError, OverflowError):
            rates.append(None)
            continue
        if not isfinite(n) or not isfinite(d) or d <= 0:
            rates.append(None)
        else:
            rates.append(scale * n / d)
    return rates
