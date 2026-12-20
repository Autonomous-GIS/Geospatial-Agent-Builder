import os, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Aggregate PA tract poverty estimates to Centre County and verify equivalence.

Inputs: acs_pa.csv and tracts_pa.gpkg in AGENT_DATA_DIR (or --data-dir).
Output: results.csv in AGENT_WORKSPACE (or --output-dir).
"""
from __future__ import annotations
import argparse
import math
import os
from pathlib import Path
import pandas as pd

REQUIRED = {"state", "county", "GEOID", "poverty_universe_est", "below_poverty_est"}


def aggregate_county_poverty(data: pd.DataFrame, state_code: int = 42,
                             county_code: int = 27, scale: float = 100.0) -> dict:
    """Return pooled county poverty proportion and denominator-weighted tract summary.

    A tract rate is below_poverty_est / poverty_universe_est. The county rate
    pools those compatible estimated counts first. The equivalent tract summary
    is the mean of tract rates weighted by each tract's poverty-universe estimate.
    A zero-denominator tract must have zero numerator; it has no defined tract
    rate and receives zero weight. `scale=100` reports percent.
    """
    missing_cols = REQUIRED - set(data.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")
    d = data.loc[(data["state"] == state_code) & (data["county"] == county_code)].copy()
    if d.empty:
        raise ValueError("No records for requested state/county")
    if d["GEOID"].isna().any() or d["GEOID"].astype(str).duplicated().any():
        raise ValueError("Selected tract GEOIDs must be nonmissing and unique")
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be finite and positive")
    for col in ("poverty_universe_est", "below_poverty_est"):
        d[col] = pd.to_numeric(d[col], errors="coerce")
        if d[col].isna().any() or not d[col].map(math.isfinite).all():
            raise ValueError(f"{col} contains missing or non-finite values")
        if (d[col] < 0).any():
            raise ValueError(f"{col} contains negative counts")
    den = d["poverty_universe_est"]
    num = d["below_poverty_est"]
    if (num > den).any():
        raise ValueError("Below-poverty estimate cannot exceed its poverty universe")
    if ((den == 0) & (num != 0)).any():
        raise ValueError("A zero denominator must have a zero numerator")
    total_num = math.fsum(num.tolist())
    total_den = math.fsum(den.tolist())
    if total_den <= 0:
        raise ValueError("County poverty-universe total must be positive")
    county_rate = scale * total_num / total_den
    valid = den > 0
    tract_rates = num[valid] / den[valid]
    weighted_rate = scale * math.fsum((tract_rates * den[valid]).tolist()) / math.fsum(den[valid].tolist())
    unweighted_rate = scale * math.fsum(tract_rates.tolist()) / len(tract_rates)
    if not math.isclose(county_rate, weighted_rate, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError("Pooled and denominator-weighted tract rates disagree")
    return {
        "state_code": state_code, "county_code": county_code,
        "tracts_in_scope": int(len(d)), "tracts_with_positive_denominator": int(valid.sum()),
        "tracts_zero_denominator": int((den == 0).sum()),
        "numerator_below_poverty_est": total_num,
        "denominator_poverty_universe_est": total_den,
        "county_rate": county_rate, "weighted_tract_rate": weighted_rate,
        "unweighted_tract_mean": unweighted_rate,
    }


def _self_tests() -> None:
    # Unequal denominators distinguish weighted from unweighted means; zero-denom tract is excluded.
    synthetic = pd.DataFrame({"state": [42]*3, "county": [27]*3,
        "GEOID": ["a", "b", "c"], "poverty_universe_est": [10, 90, 0],
        "below_poverty_est": [3, 9, 0]})
    out = aggregate_county_poverty(synthetic)
    assert math.isclose(out["county_rate"], 12.0)
    assert math.isclose(out["weighted_tract_rate"], 12.0)
    assert math.isclose(out["unweighted_tract_mean"], 20.0)
    assert out["tracts_with_positive_denominator"] == 2
    # Fail closed for duplicate geography, missing input, invalid subset, and zero-denominator event.
    for bad in [pd.concat([synthetic, synthetic.iloc[[0]]], ignore_index=True),
                synthetic.assign(below_poverty_est=[3, float("nan"), 0]),
                synthetic.assign(below_poverty_est=[11, 9, 0]),
                synthetic.assign(below_poverty_est=[3, 9, 1])]:
        try:
            aggregate_county_poverty(bad)
        except (ValueError, AssertionError):
            pass
        else:
            raise AssertionError("Invalid test input unexpectedly accepted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args = parser.parse_args()
    _self_tests()
    csv_path = args.data_dir / "acs_pa.csv"
    d = pd.read_csv(csv_path, dtype={"GEOID": "string"})
    result = aggregate_county_poverty(d)

    # Cross-check the selected tract set against supplied boundary identifiers.
    # Geometry is not used to allocate or calculate these already-ID-keyed counts.
    try:
        import geopandas as gpd
    except ImportError as e:
        raise RuntimeError("GeoPandas required for input geometry-ID audit") from e
    polygons = gpd.read_file(args.data_dir / "tracts_pa.gpkg", layer="tracts")
    c = d.loc[(d.state == 42) & (d.county == 27)]
    g = polygons.loc[(polygons["STATEFP"].astype(str).str.zfill(2) == "42") &
                     (polygons["COUNTYFP"].astype(str).str.zfill(3) == "027")]
    if c.GEOID.nunique() != len(c) or g.GEOID.nunique() != len(g):
        raise ValueError("Duplicate selected tract IDs in table or geometry")
    if set(c.GEOID) != set(g.GEOID):
        raise ValueError("CSV and polygon tract GEOID coverage do not match")
    if polygons.crs is None or not g.geometry.is_valid.all() or g.geometry.is_empty.any() or g.geometry.isna().any():
        raise ValueError("Missing CRS or invalid/empty/null Centre County geometry")

    common = {"geography": "Centre County, Pennsylvania", "numerator_below_poverty_est": result["numerator_below_poverty_est"],
              "denominator_poverty_universe_est": result["denominator_poverty_universe_est"],
              "tracts_in_scope": result["tracts_in_scope"],
              "tracts_with_positive_denominator": result["tracts_with_positive_denominator"]}
    rows = [
        {"method": "Pooled county rate", **common, "rate_percent": result["county_rate"],
         "weighting": "Sum below-poverty estimates / sum poverty-universe estimates"},
        {"method": "Denominator-weighted tract-rate summary", **common, "rate_percent": result["weighted_tract_rate"],
         "weighting": "Tract rate weighted by poverty-universe estimate"},
        {"method": "Unweighted tract-rate mean (contrast)", **common, "rate_percent": result["unweighted_tract_mean"],
         "weighting": "Equal weight across 40 tracts with positive poverty universe"},
    ]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(args.output_dir / "results.csv", index=False, float_format="%.12g")
    print(f"PASS: self-tests; {result['tracts_in_scope']} tracts; geometry ID/validity audit; "
          f"pooled={result['county_rate']:.8f}%, weighted={result['weighted_tract_rate']:.8f}%")

if __name__ == "__main__":
    main()
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')