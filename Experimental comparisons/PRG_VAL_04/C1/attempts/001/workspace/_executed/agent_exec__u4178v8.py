import os, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Aggregate tract poverty estimates to a county rate and verify equivalence.

Inputs are read-only. Outputs (results.csv) are written beside this script.
"""
from __future__ import annotations

import os
from pathlib import Path
import numpy as np
import pandas as pd

NUMERATOR = "below_poverty_est"
DENOMINATOR = "poverty_universe_est"
SCALE = 100.0  # percent


def _validated_county_rows(
    tracts: pd.DataFrame, *, state_fips: int, county_fips: int
) -> pd.DataFrame:
    """Select and validate one county's tract estimates; never impute missing."""
    required = {"state", "county", "GEOID", NUMERATOR, DENOMINATOR}
    missing_cols = required.difference(tracts.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")
    mask = (pd.to_numeric(tracts.state, errors="raise") == state_fips) & (
        pd.to_numeric(tracts.county, errors="raise") == county_fips
    )
    data = tracts.loc[mask, ["GEOID", NUMERATOR, DENOMINATOR]].copy()
    if data.empty:
        raise ValueError("No tract records found for the requested county.")
    if data.GEOID.isna().any() or data.GEOID.duplicated().any():
        raise ValueError("County tract GEOIDs must be present and unique.")
    if data[[NUMERATOR, DENOMINATOR]].isna().any().any():
        raise ValueError("Missing/suppressed estimates found; do not treat as zero.")
    for col in (NUMERATOR, DENOMINATOR):
        data[col] = pd.to_numeric(data[col], errors="raise").astype(float)
        if not np.isfinite(data[col]).all() or (data[col] < 0).any():
            raise ValueError(f"{col} must contain finite, nonnegative values.")
    if (data[NUMERATOR] > data[DENOMINATOR]).any():
        raise ValueError("Below-poverty estimate exceeds poverty-universe estimate.")
    if ((data[DENOMINATOR] == 0) & (data[NUMERATOR] != 0)).any():
        raise ValueError("Positive count with a zero poverty-universe denominator.")
    return data


def aggregate_county_poverty(
    tracts: pd.DataFrame,
    *,
    state_fips: int = 42,
    county_fips: int = 27,
    scale: float = SCALE,
) -> dict:
    """Sum counts and denominators, then calculate a crude county poverty rate.

    Rate = sum(below-poverty estimates) / sum(poverty-universe estimates) * scale.
    A zero aggregate denominator is undefined and raises an error.
    """
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a positive finite number")
    data = _validated_county_rows(
        tracts, state_fips=state_fips, county_fips=county_fips
    )
    numerator = float(data[NUMERATOR].sum())
    denominator = float(data[DENOMINATOR].sum())
    if denominator <= 0:
        raise ValueError("County poverty-universe denominator must be positive.")
    return {
        "state_fips": int(state_fips),
        "county_fips": int(county_fips),
        "tract_count": int(len(data)),
        "tracts_with_positive_denominator": int((data[DENOMINATOR] > 0).sum()),
        "numerator_below_poverty": numerator,
        "denominator_poverty_universe": denominator,
        "rate": numerator / denominator * scale,
        "rate_scale": float(scale),
    }


def weighted_tract_rate(
    tracts: pd.DataFrame,
    *,
    state_fips: int = 42,
    county_fips: int = 27,
    scale: float = SCALE,
) -> float:
    """Return poverty-universe-weighted tract rate (same as aggregate rate).

    Tracts with denominator zero have undefined rates and zero weight; they are
    omitted from the weighted mean. Counts and denominators are validated.
    """
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be a positive finite number")
    data = _validated_county_rows(
        tracts, state_fips=state_fips, county_fips=county_fips
    )
    valid = data[DENOMINATOR] > 0
    if not valid.any():
        raise ValueError("No positive tract denominators to weight.")
    rates = data.loc[valid, NUMERATOR] / data.loc[valid, DENOMINATOR] * scale
    weights = data.loc[valid, DENOMINATOR]
    return float(np.average(rates, weights=weights))


def run_tests() -> None:
    """Small deterministic checks of arithmetic and input safeguards."""
    toy = pd.DataFrame({
        "state": [42, 42, 42], "county": [27, 27, 27],
        "GEOID": ["42027000001", "42027000002", "42027000003"],
        NUMERATOR: [1.0, 9.0, 0.0], DENOMINATOR: [10.0, 90.0, 0.0],
    })
    got = aggregate_county_poverty(toy)
    weighted = weighted_tract_rate(toy)
    assert got["numerator_below_poverty"] == 10
    assert got["denominator_poverty_universe"] == 100
    assert np.isclose(got["rate"], 10.0)
    assert np.isclose(weighted, got["rate"])
    for bad in (toy.assign(**{NUMERATOR: [1.0, np.nan, 0.0]}),
                pd.concat([toy, toy.iloc[[0]]], ignore_index=True)):
        try:
            aggregate_county_poverty(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid data should be rejected")


def main() -> None:
    run_tests()
    input_dir = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
    output_dir = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
    source = pd.read_csv(input_dir / "acs_pa.csv")
    # PA FIPS=42; Centre County FIPS=027. No geographic redistribution is needed:
    # source estimates are tract records nested within the requested county.
    county = aggregate_county_poverty(source, state_fips=42, county_fips=27)
    tract_weighted = weighted_tract_rate(source, state_fips=42, county_fips=27)
    difference = tract_weighted - county["rate"]
    if not np.isclose(tract_weighted, county["rate"], rtol=1e-12, atol=1e-12):
        raise AssertionError("Weighted tract-rate result does not match county rate")

    methods = [
        ("aggregate_counts_then_rate", county["rate"]),
        ("poverty-universe-weighted_mean_of_tract_rates", tract_weighted),
    ]
    rows = []
    for method, rate in methods:
        rows.append({
            "method": method,
            "county": "Centre County, Pennsylvania",
            "state_fips": county["state_fips"],
            "county_fips": county["county_fips"],
            "tract_count": county["tract_count"],
            "tracts_with_positive_denominator": county["tracts_with_positive_denominator"],
            "numerator_below_poverty": int(county["numerator_below_poverty"]),
            "denominator_poverty_universe": int(county["denominator_poverty_universe"]),
            "rate_percent": rate,
            "difference_from_aggregate_percentage_points": (
                0.0 if method == "aggregate_counts_then_rate" else difference
            ),
            "rate_scale": "per 100 (percent)",
        })
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output_dir / "results.csv", index=False, float_format="%.12f")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')