"""Small dependency-free helpers for count thematic-map preparation."""
from math import isfinite
from typing import Iterable, Optional, Union

Number = Union[int, float]

def rates_per(counts: Iterable[Optional[Number]], denominators: Iterable[Optional[Number]], scale: Number = 1) -> list[Optional[float]]:
    """Return count/denominator * scale; preserve unknown or zero exposure as None.

    Counts may be fractional if they are weighted/modelled. Negative or non-finite
    known values and nonpositive/non-finite scales are rejected.
    """
    cs, ds = list(counts), list(denominators)
    if len(cs) != len(ds):
        raise ValueError("counts and denominators must have equal length")
    if not isinstance(scale, (int, float)) or not isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a finite positive number")
    result: list[Optional[float]] = []
    for i, (count, denom) in enumerate(zip(cs, ds)):
        if count is not None and (not isinstance(count, (int, float)) or not isfinite(count) or count < 0):
            raise ValueError(f"invalid count at position {i}")
        if denom is not None and (not isinstance(denom, (int, float)) or not isfinite(denom) or denom < 0):
            raise ValueError(f"invalid denominator at position {i}")
        if count is None or denom is None:
            result.append(None)
        elif denom == 0:
            result.append(None)
        else:
            result.append(float(count / denom * scale))
    return result
