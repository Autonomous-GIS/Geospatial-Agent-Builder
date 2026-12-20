import os, textwrap, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script=r'''"""Aggregate tract poverty estimates into a county poverty rate.

Expected input columns: state, county, GEOID, poverty_universe_est,
below_poverty_est. Rates are proportions (not percentages) until presentation.
"""
from __future__ import annotations

import os
from pathlib import Path
import unittest

import pandas as pd


def aggregate_county(data: pd.DataFrame, state_fips: int = 42,
                     county_fips: int = 27) -> dict:
    """Return a count-weighted county poverty summary for the selected FIPS.

    County rate = sum(below-poverty estimates) / sum(poverty-universe
    estimates). The equivalent tract-rate summary weights each tract rate by
    its poverty-universe estimate. Tracts with a zero universe have undefined
    tract rates; they contribute zero to both sums and are omitted from the
    weighted average. Invalid/missing estimates and duplicate tract GEOIDs
    within the selected county raise ValueError rather than silently biasing
    the aggregate.
    """
    needed = {"state", "county", "GEOID", "poverty_universe_est", "below_poverty_est"}
    absent = needed.difference(data.columns)
    if absent:
        raise ValueError(f"Missing required columns: {sorted(absent)}")
    d = data.loc[(data["state"] == state_fips) & (data["county"] == county_fips)].copy()
    if d.empty:
        raise ValueError(f"No tracts found for state={state_fips}, county={county_fips}")
    if d["GEOID"].isna().any() or d["GEOID"].duplicated().any():
        raise ValueError("Selected county contains missing or duplicate GEOIDs")
    cols = ["poverty_universe_est", "below_poverty_est"]
    estimates = d[cols].apply(pd.to_numeric, errors="coerce")
    if estimates.isna().any().any():
        raise ValueError("Poverty estimates must be present and numeric")
    if (estimates < 0).any().any():
        raise ValueError("Poverty estimates cannot be negative")
    if (estimates["below_poverty_est"] > estimates["poverty_universe_est"]).any():
        raise ValueError("Below-poverty estimate cannot exceed poverty universe")

    denom = float(estimates["poverty_universe_est"].sum())
    numerator = float(estimates["below_poverty_est"].sum())
    if denom <= 0:
        raise ValueError("County poverty universe must have a positive total")
    eligible = estimates["poverty_universe_est"] > 0
    tract_rates = (estimates.loc[eligible, "below_poverty_est"] /
                   estimates.loc[eligible, "poverty_universe_est"])
    weights = estimates.loc[eligible, "poverty_universe_est"]
    weighted_rate = float((tract_rates * weights).sum() / weights.sum())
    return {
        "state_fips": int(state_fips), "county_fips": int(county_fips),
        "tract_count": int(len(d)), "zero_universe_tract_count": int((~eligible).sum()),
        "poverty_universe_est": denom, "below_poverty_est": numerator,
        "county_rate": numerator / denom,
        "weighted_tract_rate": weighted_rate,
        "weighted_rate_difference": (numerator / denom) - weighted_rate,
        "unweighted_mean_tract_rate": float(tract_rates.mean()),
    }


class AggregationTests(unittest.TestCase):
    def test_aggregate_and_weighted_identity_with_zero_denominator(self):
        sample = pd.DataFrame({
            "state": [42, 42, 42], "county": [27, 27, 27],
            "GEOID": ["a", "b", "c"],
            "poverty_universe_est": [100, 300, 0],
            "below_poverty_est": [10, 90, 0],
        })
        result = aggregate_county(sample)
        self.assertAlmostEqual(result["county_rate"], 0.25)
        self.assertAlmostEqual(result["weighted_tract_rate"], 0.25)
        self.assertAlmostEqual(result["weighted_rate_difference"], 0.0)
        self.assertEqual(result["zero_universe_tract_count"], 1)
        self.assertAlmostEqual(result["unweighted_mean_tract_rate"], 0.20)

    def test_filters_fips(self):
        sample = pd.DataFrame({
            "state": [42, 42], "county": [27, 1], "GEOID": ["a", "b"],
            "poverty_universe_est": [100, 100], "below_poverty_est": [20, 90],
        })
        self.assertAlmostEqual(aggregate_county(sample)["county_rate"], 0.20)

    def test_rejects_duplicate_tract(self):
        sample = pd.DataFrame({
            "state": [42, 42], "county": [27, 27], "GEOID": ["a", "a"],
            "poverty_universe_est": [100, 100], "below_poverty_est": [20, 30],
        })
        with self.assertRaises(ValueError):
            aggregate_county(sample)


def main():
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent))
    out_dir = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
    source = data_dir / "acs_pa.csv"
    if not source.exists():
        raise FileNotFoundError(f"Expected input CSV: {source}")
    frame = pd.read_csv(source, dtype={"GEOID": "string"})
    result = aggregate_county(frame, 42, 27)
    result["county"] = "Centre County, Pennsylvania"
    result["state_abbr"] = "PA"
    result["rate_percent"] = 100 * result["county_rate"]
    result["weighted_tract_rate_percent"] = 100 * result["weighted_tract_rate"]
    result["weighted_rate_difference_percentage_points"] = 100 * result["weighted_rate_difference"]
    result["unweighted_mean_tract_rate_percent"] = 100 * result["unweighted_mean_tract_rate"]
    columns = ["county", "state_abbr", "state_fips", "county_fips", "tract_count",
               "zero_universe_tract_count", "poverty_universe_est", "below_poverty_est",
               "county_rate", "rate_percent", "weighted_tract_rate",
               "weighted_tract_rate_percent", "weighted_rate_difference",
               "weighted_rate_difference_percentage_points", "unweighted_mean_tract_rate",
               "unweighted_mean_tract_rate_percent"]
    pd.DataFrame([{key: result[key] for key in columns}]).to_csv(out_dir / "results.csv", index=False)
    print(f"Wrote {out_dir / 'results.csv'}")


if __name__ == "__main__":
    unittest.main(argv=["analysis.py"], exit=False, verbosity=2)
    main()
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')