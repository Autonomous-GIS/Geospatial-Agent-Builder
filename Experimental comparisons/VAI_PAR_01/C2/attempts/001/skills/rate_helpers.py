"""Small helpers for demographic rate aggregation. See SKILL.md for assumptions."""
import numpy as np
import pandas as pd

def aggregate_rate_records(records, by, numerator, denominator, scale=1.0):
    """Aggregate compatible count records; return JSON-safe rows.

    Incomplete groups get a null rate; invalid complete rows raise ValueError.
    This does not validate metadata, geographic overlap, or suppressed sentinels.
    """
    by_cols = [by] if isinstance(by, str) else list(by)
    if not by_cols:
        raise ValueError("at least one grouping column is required")
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be finite and positive")
    frame = pd.DataFrame(records)
    required = by_cols + [numerator, denominator]
    if any(c not in frame.columns for c in required):
        raise KeyError("missing required columns")
    complete = frame[numerator].notna() & frame[denominator].notna()
    valid = complete & (frame[numerator] >= 0) & (frame[denominator] > 0)
    if (complete & ~valid).any():
        raise ValueError("negative counts or nonpositive denominator")
    frame["_valid"] = valid
    frame["_n"] = frame[numerator].where(valid)
    frame["_d"] = frame[denominator].where(valid)
    grouped = frame.groupby(by_cols, dropna=False).agg(
        numerator_sum=("_n", "sum"), denominator_sum=("_d", "sum"),
        n_rows=(numerator, "size"), n_valid=("_valid", "sum"))
    grouped["has_incomplete_input"] = grouped["n_valid"] < grouped["n_rows"]
    grouped["rate"] = scale * grouped["numerator_sum"] / grouped["denominator_sum"]
    grouped.loc[grouped["has_incomplete_input"], "rate"] = np.nan
    grouped.loc[grouped["n_valid"] == 0, ["numerator_sum", "denominator_sum", "rate"]] = np.nan
    result = grouped.reset_index()
    result = result.astype(object).where(pd.notna(result), None)
    return result.to_dict(orient="records")

def direct_standardized_rate(age_rates, weights):
    """Compute sum(rate_age * standard weight); requires complete aligned ages."""
    rates = list(age_rates)
    w = list(weights)
    if not rates or len(rates) != len(w):
        raise ValueError("rates and weights must have equal nonzero lengths")
    if any(x is None or not np.isfinite(x) for x in rates):
        raise ValueError("all age-specific rates must be finite")
    if any(x is None or not np.isfinite(x) or x < 0 for x in w):
        raise ValueError("weights must be finite and nonnegative")
    if not np.isclose(sum(w), 1.0):
        raise ValueError("standard weights must sum to one")
    return float(sum(r * weight for r, weight in zip(rates, w)))
