"""Small validated helper for area-level capacity rates."""
import numpy as np
import pandas as pd

def capacity_rate(capacity: pd.Series, population: pd.Series, scale: float = 1000.0) -> pd.Series:
    """Return capacity per `scale` residents; missing/nonpositive denominators -> NaN.

    Inputs must be aligned Series in a single capacity unit and resident counts.
    Missing capacity/population remain missing. Negative or infinite known inputs
    are rejected rather than silently interpreted.
    """
    if not isinstance(capacity, pd.Series) or not isinstance(population, pd.Series):
        raise TypeError("capacity and population must be pandas Series")
    if not capacity.index.equals(population.index):
        raise ValueError("capacity and population indexes must align exactly")
    if not np.isscalar(scale) or not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a finite positive number")
    c = pd.to_numeric(capacity, errors="raise").astype(float)
    p = pd.to_numeric(population, errors="raise").astype(float)
    for label, values in (("capacity", c), ("population", p)):
        known = values.dropna().to_numpy()
        if not np.isfinite(known).all():
            raise ValueError(f"{label} must not contain infinite values")
        if (known < 0).any():
            raise ValueError(f"{label} must not contain negative values")
    valid = c.notna() & p.notna() & p.gt(0)
    result = pd.Series(np.nan, index=c.index, dtype=float, name="capacity_rate")
    result.loc[valid] = (c.loc[valid] / p.loc[valid]) * float(scale)
    return result


def capacity_rate_values(capacity, population, scale=1000.0):
    """JSON-friendly wrapper: parallel lists in, per-scale rates/None out."""
    if len(capacity) != len(population):
        raise ValueError("capacity and population lengths must match")
    result = capacity_rate(pd.Series(capacity), pd.Series(population), scale)
    return [None if pd.isna(value) else float(value) for value in result]
