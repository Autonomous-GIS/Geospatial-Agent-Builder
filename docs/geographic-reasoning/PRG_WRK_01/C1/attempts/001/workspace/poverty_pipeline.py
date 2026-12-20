#!/usr/bin/env python3
"""Aggregate Florida tract-level ACS poverty estimates to counties.

Input contract:
  * acs_fl.csv supplies tract estimates and state/county/tract/GEOID fields.
  * counties.geojson supplies county polygons with GEOID and STATEFP fields.

The input files do not specify the ACS release/table or provide margins of
error. Thus counts below are sums of the supplied tract estimates, not a
substitute for published county-level ACS estimates; the derived poverty rate
is a ratio of those summed estimates. No MOE is calculated or implied.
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
COUNTY_GEOID_LENGTH = 5
TRACT_GEOID_LENGTH = 11
SUM_FIELDS = (
    "total_population_est",
    "poverty_universe_est",
    "below_poverty_est",
)
REQUIRED_CSV = {
    "GEOID", "state", "county", *SUM_FIELDS,
}
OUTPUT_COLUMNS = [
    "GEOID", "county_name", "tract_count", "total_population_estimate",
    "poverty_universe_estimate", "below_poverty_estimate",
    "above_poverty_estimate", "poverty_rate_pct",
]


def _clean_code(values: pd.Series, width: int, name: str) -> pd.Series:
    """Normalize numeric-looking geography codes without losing leading zeros."""
    result = values.astype("string").str.strip()
    if result.isna().any() or result.eq("").any():
        raise ValueError(f"{name} contains missing/blank identifiers")
    # CSV parsers may expose integral code values as e.g. '1.0'; accept these
    # only when the decimal portion is all zero, then restore the code width.
    result = result.str.replace(r"^(\d+)\.0+$", r"\1", regex=True)
    if not result.str.fullmatch(r"\d+").all():
        raise ValueError(f"{name} must contain digits only")
    if result.str.len().gt(width).any():
        raise ValueError(f"{name} contains codes longer than {width} digits")
    return result.str.zfill(width)


def read_tract_estimates(path: str | Path) -> pd.DataFrame:
    """Read and validate Florida tract estimates; keep GEOIDs as strings."""
    df = pd.read_csv(path, dtype={"GEOID": "string", "state": "string", "county": "string"})
    missing = REQUIRED_CSV - set(df.columns)
    if missing:
        raise ValueError(f"ACS CSV missing required columns: {sorted(missing)}")
    df = df.copy()
    df["GEOID"] = df["GEOID"].astype("string").str.strip()
    if df["GEOID"].isna().any() or not df["GEOID"].str.fullmatch(r"\d{11}").all():
        raise ValueError("GEOID must be a nonmissing 11-digit tract identifier")
    df["state"] = _clean_code(df["state"], 2, "state")
    df["county"] = _clean_code(df["county"], 3, "county")
    if not df["state"].eq(STATE_FIPS).all():
        raise ValueError(f"Expected only Florida tract records (state FIPS {STATE_FIPS})")
    if not df["GEOID"].str[:2].eq(df["state"]).all() or not df["GEOID"].str[2:5].eq(df["county"]).all():
        raise ValueError("GEOID does not agree with state/county component fields")
    if df["GEOID"].duplicated().any():
        dupes = df.loc[df["GEOID"].duplicated(), "GEOID"].head().tolist()
        raise ValueError(f"Duplicate tract GEOIDs: {dupes}")
    for field in SUM_FIELDS:
        df[field] = pd.to_numeric(df[field], errors="coerce")
        if df[field].isna().any() or not np.isfinite(df[field]).all():
            raise ValueError(f"{field} has missing or nonnumeric estimates")
        if df[field].lt(0).any():
            raise ValueError(f"{field} contains negative estimates")
        if not np.equal(df[field], np.floor(df[field])).all():
            raise ValueError(f"{field} must contain integer count estimates")
    if df["below_poverty_est"].gt(df["poverty_universe_est"]).any():
        raise ValueError("Below-poverty estimate exceeds poverty-universe estimate")
    return df


def aggregate_counties(tracts: pd.DataFrame) -> pd.DataFrame:
    """Sum compatible tract count estimates and calculate a weighted rate."""
    required = {"GEOID", *SUM_FIELDS}
    missing = required - set(tracts.columns)
    if missing:
        raise ValueError(f"Tract dataframe missing columns: {sorted(missing)}")
    d = tracts.copy()
    d["GEOID"] = d["GEOID"].astype("string").str.strip()
    if d["GEOID"].isna().any() or not d["GEOID"].str.fullmatch(r"\d{11}").all():
        raise ValueError("GEOID must contain 11-digit tract identifiers")
    if d["GEOID"].duplicated().any():
        raise ValueError("Duplicate tract GEOIDs")
    for col in SUM_FIELDS:
        d[col] = pd.to_numeric(d[col], errors="coerce")
        if d[col].isna().any() or not np.isfinite(d[col]).all() or d[col].lt(0).any():
            raise ValueError(f"Invalid values in {col}")
        if not np.equal(d[col], np.floor(d[col])).all():
            raise ValueError(f"{col} must contain integer count estimates")
    if d["below_poverty_est"].gt(d["poverty_universe_est"]).any():
        raise ValueError("Below-poverty estimate exceeds poverty-universe estimate")
    d["GEOID"] = d["GEOID"].str[:COUNTY_GEOID_LENGTH]
    grouped = d.groupby("GEOID", as_index=False, sort=True).agg(
        tract_count=("GEOID", "size"),
        total_population_estimate=("total_population_est", "sum"),
        poverty_universe_estimate=("poverty_universe_est", "sum"),
        below_poverty_estimate=("below_poverty_est", "sum"),
    )
    count_columns = [
        "total_population_estimate", "poverty_universe_estimate",
        "below_poverty_estimate",
    ]
    grouped[count_columns] = grouped[count_columns].astype("int64")
    grouped["above_poverty_estimate"] = (
        grouped["poverty_universe_estimate"] - grouped["below_poverty_estimate"]
    ).astype("int64")
    denominator = grouped["poverty_universe_estimate"].where(
        grouped["poverty_universe_estimate"].ne(0)
    )
    grouped["poverty_rate_pct"] = 100 * grouped["below_poverty_estimate"] / denominator
    return grouped[OUTPUT_COLUMNS[:1] + OUTPUT_COLUMNS[2:]]


def summarize_with_boundaries(
    tracts: pd.DataFrame, boundaries: gpd.GeoDataFrame
) -> gpd.GeoDataFrame:
    """Aggregate tracts, join to Florida county boundaries, and validate coverage."""
    if "GEOID" not in boundaries.columns or "STATEFP" not in boundaries.columns:
        raise ValueError("County boundaries require GEOID and STATEFP columns")
    if boundaries.crs is None:
        raise ValueError("County boundaries have no CRS")
    counties = boundaries.copy()
    counties["GEOID"] = counties["GEOID"].astype("string").str.strip()
    counties["STATEFP"] = _clean_code(counties["STATEFP"], 2, "STATEFP")
    counties = counties.loc[counties["STATEFP"].eq(STATE_FIPS)].copy()
    if counties.empty:
        raise ValueError("No Florida county boundaries found")
    if not counties["GEOID"].str.fullmatch(r"\d{5}").all():
        raise ValueError("Florida county GEOIDs must be five digits")
    if counties["GEOID"].duplicated().any():
        raise ValueError("Duplicate Florida county boundary GEOIDs")
    if not counties["GEOID"].str[:2].eq(STATE_FIPS).all():
        raise ValueError("County GEOID does not have Florida state prefix")
    if counties.geometry.isna().any() or counties.geometry.is_empty.any():
        raise ValueError("County boundaries contain null or empty geometry")
    if not counties.geometry.is_valid.all():
        raise ValueError("County boundaries contain invalid geometry")

    summary = aggregate_counties(tracts)
    tract_counties = set(summary["GEOID"])
    boundary_counties = set(counties["GEOID"])
    if tract_counties != boundary_counties:
        missing_geometry = sorted(tract_counties - boundary_counties)
        missing_data = sorted(boundary_counties - tract_counties)
        raise ValueError(
            f"County coverage mismatch; no boundary={missing_geometry}; no tract data={missing_data}"
        )
    if "NAME" in counties.columns:
        counties = counties.rename(columns={"NAME": "county_name"})
        counties["county_name"] = counties["county_name"].astype("string").str.strip()
        counties["county_name"] = counties["county_name"].where(
            counties["county_name"].str.lower().str.endswith("county"),
            counties["county_name"] + " County",
        )
    else:
        counties["county_name"] = counties["GEOID"]
    result = counties[["GEOID", "county_name", "geometry"]].merge(
        summary, on="GEOID", how="left", validate="one_to_one", indicator=True
    )
    if not result["_merge"].eq("both").all():
        raise ValueError("Not all county boundary features matched estimates")
    result = result.drop(columns="_merge").sort_values("GEOID").reset_index(drop=True)
    if result["poverty_rate_pct"].dropna().gt(100).any():
        raise ValueError("Derived poverty rate exceeds 100 percent")
    return gpd.GeoDataFrame(result, geometry="geometry", crs=counties.crs)


def run_pipeline(
    csv_path: str | Path,
    boundary_path: str | Path,
    csv_output: str | Path,
    gpkg_output: str | Path,
) -> gpd.GeoDataFrame:
    """Run from supplied inputs and write CSV and GeoPackage deliverables."""
    tracts = read_tract_estimates(csv_path)
    boundaries = gpd.read_file(boundary_path)
    result = summarize_with_boundaries(tracts, boundaries)
    csv_path_out, gpkg_path_out = Path(csv_output), Path(gpkg_output)
    csv_path_out.parent.mkdir(parents=True, exist_ok=True)
    gpkg_path_out.parent.mkdir(parents=True, exist_ok=True)
    result[OUTPUT_COLUMNS].to_csv(csv_path_out, index=False, na_rep="")
    result.to_file(gpkg_path_out, layer="county_poverty", driver="GPKG", index=False)
    return result


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_data = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    default_out = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser.add_argument("--acs-csv", type=Path, default=default_data / "acs_fl.csv")
    parser.add_argument("--counties", type=Path, default=default_data / "counties.geojson")
    parser.add_argument("--csv-output", type=Path, default=default_out / "fl_county_poverty.csv")
    parser.add_argument("--gpkg-output", type=Path, default=default_out / "fl_county_poverty.gpkg")
    args = parser.parse_args(argv)
    result = run_pipeline(args.acs_csv, args.counties, args.csv_output, args.gpkg_output)
    print(f"Wrote {len(result)} counties; CRS={result.crs}; outputs: {args.csv_output}, {args.gpkg_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
