import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Reproducible county-level Florida ACS poverty summary.

Input ACS rows are census-tract estimates. Additive population counts are summed
within county; the poverty rate is recalculated from the summed numerator and
poverty universe. Tract median household incomes are intentionally not averaged
or summed: medians cannot be aggregated into a valid county median.

Defaults use AGENT_DATA_DIR for inputs and AGENT_WORKSPACE for outputs. Run:
    python poverty_pipeline.py [--data-dir PATH] [--output-dir PATH]
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Iterable

import geopandas as gpd
import numpy as np
import pandas as pd

STATE_FIPS = "12"
COUNTY_INPUT = "counties.geojson"
ACS_INPUT = "acs_fl.csv"
COUNT_METRICS = ("total_population_est", "poverty_universe_est", "below_poverty_est")
OUTPUT_COLUMNS = [
    "GEOID", "county_name", "state_name", "total_population_est",
    "poverty_universe_est", "below_poverty_est", "poverty_rate_pct", "tract_count",
]


def _geoid(value: object) -> str:
    """Normalize a county GEOID represented as integer or string to 5 digits."""
    text = str(value).strip()
    if text.endswith(".0"):
        text = text[:-2]
    if not text.isdigit() or len(text) > 5:
        raise ValueError(f"Invalid county GEOID: {value!r}")
    return text.zfill(5)


def summarize_acs(acs: pd.DataFrame, county_geometries: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Aggregate tract ACS estimates and attach Florida county boundaries.

    Raises ValueError for missing required fields, invalid estimate relationships,
    duplicate counties, or incomplete county coverage.
    """
    required = {"state", "county", *COUNT_METRICS}
    missing = required - set(acs.columns)
    if missing:
        raise ValueError(f"ACS input missing required columns: {sorted(missing)}")
    if not {"GEOID", "NAME", "STATEFP"}.issubset(county_geometries.columns):
        raise ValueError("County boundaries require GEOID, NAME, and STATEFP columns")
    if county_geometries.crs is None:
        raise ValueError("County boundaries must have a defined CRS")

    data = acs.copy()
    data["state"] = pd.to_numeric(data["state"], errors="raise").astype(int)
    data["county"] = pd.to_numeric(data["county"], errors="raise").astype(int)
    data = data.loc[data["state"].eq(int(STATE_FIPS))].copy()
    if data.empty:
        raise ValueError("No Florida (state FIPS 12) ACS records found")
    for col in COUNT_METRICS:
        data[col] = pd.to_numeric(data[col], errors="raise")
        if data[col].isna().any() or (~np.isfinite(data[col])).any() or (data[col] < 0).any():
            raise ValueError(f"{col} must contain finite, nonnegative estimates")
    if (data["below_poverty_est"] > data["poverty_universe_est"]).any():
        raise ValueError("Below-poverty estimate exceeds the poverty universe")
    if (data["poverty_universe_est"] > data["total_population_est"]).any():
        raise ValueError("Poverty universe exceeds total population")

    data["GEOID"] = data.apply(lambda r: f"{int(r.state):02d}{int(r.county):03d}", axis=1)
    if data.duplicated(subset=["GEOID"] + (["tract"] if "tract" in data.columns else [])).any():
        raise ValueError("Duplicate ACS tract records detected")
    # Estimates are counts. Check before conversion so we do not silently round.
    for col in COUNT_METRICS:
        if not np.allclose(data[col], np.round(data[col])):
            raise ValueError(f"{col} contains non-integer count estimates")

    summary = data.groupby("GEOID", as_index=False, sort=True).agg(
        **{col: (col, "sum") for col in COUNT_METRICS},
        tract_count=("GEOID", "size"),
    )
    for col in COUNT_METRICS + ("tract_count",):
        summary[col] = summary[col].astype("int64")
    denom = summary["poverty_universe_est"].where(summary["poverty_universe_est"] != 0)
    summary["poverty_rate_pct"] = (100.0 * summary["below_poverty_est"] / denom).round(4)

    boundaries = county_geometries.copy()
    boundaries["GEOID"] = boundaries["GEOID"].map(_geoid)
    boundaries = boundaries.loc[boundaries["STATEFP"].astype(str).str.zfill(2).eq(STATE_FIPS)].copy()
    if boundaries["GEOID"].duplicated().any():
        raise ValueError("Duplicate Florida county GEOIDs in boundaries")
    expected, actual = set(boundaries["GEOID"]), set(summary["GEOID"])
    if expected != actual:
        raise ValueError(
            f"County coverage mismatch; missing ACS={sorted(expected-actual)}, "
            f"missing boundaries={sorted(actual-expected)}"
        )
    boundaries = boundaries[["GEOID", "NAME", "geometry"]].rename(columns={"NAME": "county_name"})
    result = boundaries.merge(summary, on="GEOID", how="inner", validate="one_to_one")
    result["state_name"] = "Florida"
    result = result[OUTPUT_COLUMNS + ["geometry"]].sort_values("GEOID").reset_index(drop=True)
    if result.geometry.isna().any() or result.geometry.is_empty.any():
        raise ValueError("County boundaries contain empty or missing geometries")
    return gpd.GeoDataFrame(result, geometry="geometry", crs=county_geometries.crs)


def build_pipeline(data_dir: os.PathLike | str, output_dir: os.PathLike | str) -> tuple[Path, Path]:
    """Read the source ACS CSV/counties GeoJSON, then write CSV and GeoPackage."""
    data_dir, output_dir = Path(data_dir), Path(output_dir)
    acs_path = data_dir / ACS_INPUT
    county_path = data_dir / COUNTY_INPUT
    if not acs_path.is_file() or not county_path.is_file():
        raise FileNotFoundError(f"Required inputs: {acs_path} and {county_path}")
    # GEOID strings preserve leading zeros; numeric source columns are normalized
    # inside summarize_acs. chunksize is unnecessary for this ~5k-record file.
    acs = pd.read_csv(acs_path, dtype={"GEOID": "string"})
    counties = gpd.read_file(county_path)
    output = summarize_acs(acs, counties)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "fl_county_poverty.csv"
    gpkg_path = output_dir / "fl_county_poverty.gpkg"
    output[OUTPUT_COLUMNS].to_csv(csv_path, index=False, na_rep="")
    output.to_file(gpkg_path, layer="county_poverty", driver="GPKG", index=False)
    return csv_path, gpkg_path


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR", "Data"))
    parser.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    args = parser.parse_args(argv)
    csv_path, gpkg_path = build_pipeline(args.data_dir, args.output_dir)
    print(f"Wrote {csv_path} and {gpkg_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''
test=r'''"""Unit tests for poverty_pipeline.py (run: python -m unittest -v)."""
import unittest

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from poverty_pipeline import summarize_acs


class SummarizeTests(unittest.TestCase):
    def setUp(self):
        self.acs = pd.DataFrame({
            "state": [12, 12, 12], "county": [1, 1, 3], "tract": [101, 102, 201],
            "total_population_est": [100, 200, 50],
            "poverty_universe_est": [90, 180, 40],
            "below_poverty_est": [9, 36, 10],
            # Non-additive income values are intentionally not part of summary.
            "median_household_income_usd_est": [10000, 90000, 30000],
        })
        self.boundaries = gpd.GeoDataFrame({
            "GEOID": ["12001", "12003"], "STATEFP": ["12", "12"],
            "NAME": ["Alpha", "Beta"],
        }, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs="EPSG:4326")

    def test_sums_counts_rate_and_join(self):
        result = summarize_acs(self.acs, self.boundaries).set_index("GEOID")
        self.assertEqual(len(result), 2)
        self.assertEqual(result.loc["12001", "total_population_est"], 300)
        self.assertEqual(result.loc["12001", "poverty_universe_est"], 270)
        self.assertEqual(result.loc["12001", "below_poverty_est"], 45)
        self.assertEqual(result.loc["12001", "tract_count"], 2)
        self.assertAlmostEqual(result.loc["12001", "poverty_rate_pct"], 100 * 45 / 270)
        self.assertEqual(result.loc["12001", "county_name"], "Alpha")
        self.assertNotIn("median_household_income_usd_est", result.columns)
        self.assertTrue(result.geometry.notna().all())

    def test_non_florida_rows_excluded(self):
        acs = pd.concat([self.acs, self.acs.iloc[[0]].assign(state=1, county=1)], ignore_index=True)
        result = summarize_acs(acs, self.boundaries)
        self.assertEqual(result.total_population_est.sum(), 350)

    def test_invalid_poverty_relationship_rejected(self):
        bad = self.acs.copy()
        bad.loc[0, "below_poverty_est"] = 99
        with self.assertRaisesRegex(ValueError, "exceeds"):
            summarize_acs(bad, self.boundaries)

    def test_incomplete_boundary_coverage_rejected(self):
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            summarize_acs(self.acs.iloc[:-1], self.boundaries)


if __name__ == "__main__":
    unittest.main()
'''
open(os.path.join(W,'poverty_pipeline.py'),'w').write(script)
open(os.path.join(W,'test_poverty_pipeline.py'),'w').write(test)
print('written')