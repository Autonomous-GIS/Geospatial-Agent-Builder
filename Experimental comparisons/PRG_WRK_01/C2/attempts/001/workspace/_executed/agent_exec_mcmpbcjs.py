import os, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Aggregate Florida tract-level ACS poverty estimates to counties.

Inputs expected (as supplied for this run):
  acs_fl.csv: one row per Florida census tract, containing the documented
    columns listed in REQUIRED_COLUMNS; estimates are treated as tract-level
    extensive counts/estimates.
  counties.geojson: county polygons with GEOID, STATEFP, COUNTYFP, NAME.

The workflow filters Florida (state FIPS 12), sums tract estimates by the
5-character state+county GEOID, and computes a pooled county poverty share as
100 * sum(below poverty) / sum(poverty universe). It does NOT average tract
percentages or sum median household income. This is a statistical aggregation,
not a boundary crosswalk. Inputs do not identify ACS release/table/period or
boundary vintage; therefore outputs must not be interpreted as a specified
vintage or as exact counts. The caller should retain the source inputs and
supply/record authoritative metadata when known.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import geopandas as gpd
import pandas as pd

STATE_FIPS = "12"
COUNTY_KEY_LENGTH = 5
REQUIRED_COLUMNS = {
    "NAME", "total_population_est", "poverty_universe_est",
    "below_poverty_est", "state", "county", "tract", "GEOID",
}
COUNT_FIELDS = ["total_population_est", "poverty_universe_est", "below_poverty_est"]
OUTPUT_FIELDS = [
    "GEOID", "county_name", "n_tracts", "total_population_est",
    "poverty_universe_est", "below_poverty_est", "poverty_rate_pct",
]


def read_tract_estimates(csv_path: Path) -> pd.DataFrame:
    """Read, scope and validate input estimates without losing ID zeros."""
    data = pd.read_csv(csv_path, dtype={
        "state": "string", "county": "string", "tract": "string", "GEOID": "string"
    })
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Missing required CSV columns: {sorted(missing)}")
    for col in ("state", "county", "tract", "GEOID"):
        data[col] = data[col].astype("string")
    data = data.loc[data["state"].eq(STATE_FIPS)].copy()
    if data.empty:
        raise ValueError("No Florida (state FIPS 12) tract records found")
    if data["GEOID"].isna().any() or data["GEOID"].duplicated().any():
        raise ValueError("Florida tract GEOIDs must be non-null and unique")
    if (data["county"].str.len() != 3).any() or (data["tract"].str.len() != 6).any():
        raise ValueError("Expected source county (3) and tract (6) identifier components")
    expected = data["state"] + data["county"] + data["tract"]
    if not data["GEOID"].eq(expected).all():
        raise ValueError("GEOID does not match source state+county+tract components")
    for col in COUNT_FIELDS:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        if data[col].isna().any() or (data[col] < 0).any():
            raise ValueError(f"{col} must contain nonnegative numeric estimates")
    if (data["below_poverty_est"] > data["poverty_universe_est"]).any():
        raise ValueError("Below-poverty estimate exceeds its poverty-universe estimate")
    return data


def aggregate_counties(tracts: pd.DataFrame) -> pd.DataFrame:
    """Sum compatible extensive estimates and calculate a pooled rate."""
    if tracts.empty:
        raise ValueError("Cannot aggregate an empty tract table")
    x = tracts.copy()
    if "county_geoid" not in x:
        x["county_geoid"] = x["GEOID"].str.slice(0, COUNTY_KEY_LENGTH)
    if x["county_geoid"].isna().any():
        raise ValueError("Null county GEOID in tract data")
    grouped = x.groupby("county_geoid", as_index=False, sort=True).agg(
        n_tracts=("GEOID", "size"),
        total_population_est=("total_population_est", "sum"),
        poverty_universe_est=("poverty_universe_est", "sum"),
        below_poverty_est=("below_poverty_est", "sum"),
    ).rename(columns={"county_geoid": "GEOID"})
    denom = grouped["poverty_universe_est"]
    grouped["poverty_rate_pct"] = (100.0 * grouped["below_poverty_est"] / denom).where(denom.ne(0))
    return grouped[OUTPUT_FIELDS]


def build_county_layer(csv_path: Path, boundary_path: Path) -> gpd.GeoDataFrame:
    """Build a complete county layer, failing on either-direction key gaps."""
    tracts = read_tract_estimates(csv_path)
    summary = aggregate_counties(tracts)
    boundaries = gpd.read_file(boundary_path)
    needed = {"GEOID", "STATEFP", "NAME", "geometry"}
    if not needed.issubset(boundaries.columns):
        raise ValueError(f"Boundary data missing fields: {sorted(needed - set(boundaries.columns))}")
    if boundaries.crs is None:
        raise ValueError("Boundary CRS is undefined; will not guess or assign one")
    fl = boundaries.loc[boundaries["STATEFP"].astype("string").eq(STATE_FIPS)].copy()
    fl["GEOID"] = fl["GEOID"].astype("string")
    if fl.empty or fl["GEOID"].isna().any() or fl["GEOID"].duplicated().any():
        raise ValueError("Florida boundary GEOIDs must be present and unique")
    if fl.geometry.isna().any() or fl.geometry.is_empty.any() or (~fl.geometry.is_valid).any():
        raise ValueError("Florida boundaries contain null, empty or invalid geometry")
    boundary_keys, data_keys = set(fl["GEOID"]), set(summary["GEOID"])
    if boundary_keys != data_keys:
        raise ValueError(
            "County coverage mismatch; only in boundaries="
            f"{sorted(boundary_keys-data_keys)[:10]}, only in data={sorted(data_keys-boundary_keys)[:10]}"
        )
    joined = fl[["GEOID", "NAME", "geometry"]].merge(
        summary, on="GEOID", how="left", validate="one_to_one", indicator=True
    )
    if not joined["_merge"].eq("both").all() or len(joined) != len(fl):
        raise ValueError("County join did not preserve one record per Florida polygon")
    joined = joined.rename(columns={"NAME": "county_name"}).drop(columns="_merge")
    joined = gpd.GeoDataFrame(joined, geometry="geometry", crs=fl.crs)
    return joined[[*OUTPUT_FIELDS, "geometry"]]


def run(csv_path: Path, boundary_path: Path, out_dir: Path) -> Tuple[Path, Path]:
    """Generate CSV and GeoPackage, reopen them, and perform delivery checks."""
    out_dir.mkdir(parents=True, exist_ok=True)
    layer = build_county_layer(csv_path, boundary_path)
    csv_out, gpkg_out = out_dir / "fl_county_poverty.csv", out_dir / "fl_county_poverty.gpkg"
    layer.drop(columns="geometry").sort_values("GEOID").to_csv(csv_out, index=False)
    # Keep source boundary CRS; no spatial measurement/reprojection is performed.
    layer.to_file(gpkg_out, layer="fl_county_poverty", driver="GPKG", index=False)

    # Read back and validate the actual delivered files.
    table = pd.read_csv(csv_out, dtype={"GEOID": "string"})
    saved = gpd.read_file(gpkg_out, layer="fl_county_poverty")
    if len(table) != len(layer) or len(saved) != len(layer):
        raise RuntimeError("Exported row/feature count differs from expected Florida counties")
    if table["GEOID"].duplicated().any() or saved["GEOID"].astype("string").duplicated().any():
        raise RuntimeError("Exported county GEOID is not unique")
    if set(table["GEOID"]) != set(layer["GEOID"]):
        raise RuntimeError("CSV county key set differs from computed output")
    if saved.crs is None or saved.crs != layer.crs or saved.geometry.isna().any() or saved.geometry.is_empty.any():
        raise RuntimeError("GeoPackage CRS or geometry validation failed")
    # Independent pooled-rate spot check for every nonzero-denominator row.
    expected = 100.0 * table["below_poverty_est"] / table["poverty_universe_est"].replace(0, float("nan"))
    if not (table["poverty_rate_pct"].sub(expected).abs().fillna(0) < 1e-8).all():
        raise RuntimeError("Exported county poverty rate does not match pooled counts")
    return csv_out, gpkg_out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True, help="Input tract ACS CSV")
    parser.add_argument("--boundaries", type=Path, required=True, help="Input county GeoJSON")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    args = parser.parse_args()
    for path in (args.csv, args.boundaries):
        if not path.is_file():
            parser.error(f"Input file not found: {path}")
    csv_out, gpkg_out = run(args.csv, args.boundaries, args.out_dir)
    print(f"CSV: {csv_out}\nGeoPackage: {gpkg_out}")

if __name__ == "__main__":
    main()
'''
tests=r'''"""Unit/integration-style tests for poverty_pipeline.py; run with pytest."""
import importlib.util
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Polygon

SCRIPT = Path(__file__).with_name("poverty_pipeline.py")
spec = importlib.util.spec_from_file_location("poverty_pipeline", SCRIPT)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


def synthetic_inputs(tmp_path):
    # Unequal tract denominators make the pooled ratio visibly unlike a mean rate.
    rows = [
        ["Tract A", 100, 10, 2, "12", "001", "000100", "12001000100"],
        ["Tract B", 900, 90, 45, "12", "001", "000200", "12001000200"],
        ["Tract C", 100, 0, 0, "12", "003", "000100", "12003000100"],
    ]
    cols = ["NAME", "total_population_est", "poverty_universe_est", "below_poverty_est",
            "state", "county", "tract", "GEOID"]
    csv = tmp_path / "tracts.csv"
    pd.DataFrame(rows, columns=cols).to_csv(csv, index=False)
    # Same source schema and a defined CRS; county 3 has a zero poverty denominator.
    polys = [Polygon([(0,0),(1,0),(1,1),(0,1)]), Polygon([(2,0),(3,0),(3,1),(2,1)])]
    boundary = gpd.GeoDataFrame({"GEOID": ["12001", "12003"], "STATEFP": ["12", "12"],
                                 "NAME": ["Alpha", "Gamma"]}, geometry=polys, crs="EPSG:4326")
    geo = tmp_path / "counties.geojson"
    boundary.to_file(geo, driver="GeoJSON")
    return csv, geo


def test_sums_counts_and_uses_pooled_rate(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    out = pipeline.build_county_layer(csv, geo).set_index("GEOID")
    row = out.loc["12001"]
    assert row["n_tracts"] == 2
    assert row["poverty_universe_est"] == 100
    assert row["below_poverty_est"] == 47
    assert row["poverty_rate_pct"] == pytest.approx(47.0)
    # 20% and 50% tract rates averaged would be 35%, not 47%.
    assert out.loc["12003", "poverty_rate_pct"] != out.loc["12003", "poverty_rate_pct"]
    assert out.crs.to_epsg() == 4326


def test_run_writes_and_reopens_deliverables(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    outdir = tmp_path / "out"
    csv_out, gpkg_out = pipeline.run(csv, geo, outdir)
    assert csv_out.name == "fl_county_poverty.csv" and csv_out.exists()
    assert gpkg_out.name == "fl_county_poverty.gpkg" and gpkg_out.exists()
    table = pd.read_csv(csv_out, dtype={"GEOID": "string"})
    saved = gpd.read_file(gpkg_out, layer="fl_county_poverty")
    assert len(table) == len(saved) == 2
    assert table.GEOID.tolist() == ["12001", "12003"]
    assert saved.GEOID.astype(str).tolist() == ["12001", "12003"]


def test_rejects_mismatched_geoid_components(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    data = pd.read_csv(csv, dtype={"state": str, "county": str, "tract": str, "GEOID": str})
    data.loc[0, "GEOID"] = "12999000100"
    data.to_csv(csv, index=False)
    with pytest.raises(ValueError, match="GEOID"):
        pipeline.build_county_layer(csv, geo)


def test_rejects_boundary_coverage_gap(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    boundary = gpd.read_file(geo).iloc[:1]
    boundary.to_file(geo, driver="GeoJSON")
    with pytest.raises(ValueError, match="coverage mismatch"):
        pipeline.build_county_layer(csv, geo)
'''
(ws/'poverty_pipeline.py').write_text(script)
(ws/'test_poverty_pipeline.py').write_text(tests)
print('wrote',ws/'poverty_pipeline.py',ws/'test_poverty_pipeline.py')