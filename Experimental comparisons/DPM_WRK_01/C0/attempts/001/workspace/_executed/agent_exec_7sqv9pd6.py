import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build Texas county hospital-record summaries joined to 2024 population.

Inputs: hospitals.csv, county_population.csv, counties.geojson in --data-dir.
Outputs: tx_county_services.csv and tx_county_services.gpkg in --output-dir.
Counts and bed totals are based only on records in hospitals.csv; they are
not claims of complete facility coverage. Missing bed values are not imputed.
"""
from __future__ import annotations
import argparse
import json
import os
import re
from pathlib import Path
import geopandas as gpd
import pandas as pd


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def fips5(value) -> str:
    """Normalize a county GEOID/FIPS value without losing leading zeroes."""
    if pd.isna(value):
        raise ValueError("Missing county FIPS/GEOID")
    s = str(value).strip()
    if s.endswith(".0"):
        s = s[:-2]
    digits = re.sub(r"\D", "", s)
    if not digits:
        raise ValueError(f"Invalid county FIPS: {value!r}")
    return digits.zfill(5)


def build(data_dir: Path, output_dir: Path) -> None:
    hospitals = pd.read_csv(data_dir / "hospitals.csv", dtype={"county_fips": "string"})
    population = pd.read_csv(data_dir / "county_population.csv", dtype={"GEOID": "string"})
    with (data_dir / "counties.geojson").open(encoding="utf-8") as fp:
        geojson = json.load(fp)

    # Build the complete Texas county frame from Census county boundaries.
    tx_features = [f for f in geojson["features"] if str(f["properties"]["STATEFP"]).zfill(2) == "48"]
    if not tx_features:
        raise ValueError("No Texas features found in counties.geojson")
    county_rows = []
    for feature in tx_features:
        props = feature["properties"]
        county_rows.append({
            "GEOID": fips5(props.get("GEOID", str(props["STATEFP"]) + str(props["COUNTYFP"]))),
            "county_name": props["NAME"],
            "county_area_sq_mi": props.get("CENSUSAREA"),
        })
    counties = pd.DataFrame(county_rows)
    if counties.GEOID.duplicated().any():
        raise ValueError("Duplicate Texas county GEOIDs in boundary source")

    pop = population.copy()
    pop["GEOID"] = pop["GEOID"].map(fips5)
    pop = pop.loc[pop.GEOID.str.startswith("48")].copy()
    if pop.GEOID.duplicated().any():
        raise ValueError("Duplicate Texas GEOIDs in population source")
    if "population_2024" not in pop:
        raise ValueError("population_2024 field missing")
    pop["population_2024"] = pd.to_numeric(pop["population_2024"], errors="raise").astype("int64")
    counties = counties.merge(pop[["GEOID", "population_2024"]], on="GEOID", how="left", validate="one_to_one")
    if counties.population_2024.isna().any():
        missing = counties.loc[counties.population_2024.isna(), "GEOID"].tolist()
        raise ValueError(f"Texas counties missing population estimates: {missing}")

    h = hospitals.loc[hospitals["state"].astype("string").str.upper().eq("TX")].copy()
    h["GEOID"] = h["county_fips"].map(fips5)
    h["status_norm"] = h["status"].astype("string").str.strip().str.upper()
    h["type_norm"] = h["type"].astype("string").str.strip().str.upper()
    h["beds_num"] = pd.to_numeric(h["beds"], errors="coerce")
    h["trauma_norm"] = h["trauma"].astype("string").str.strip().str.upper()
    h["helipad_norm"] = h["helipad"].astype("string").str.strip().str.upper()
    unknown = sorted(set(h.GEOID) - set(counties.GEOID))
    if unknown:
        raise ValueError(f"Texas hospital rows have GEOIDs absent from county source: {unknown}")

    # Every count is a number of source records. Bed sums use known values only;
    # separate known/missing counts make that treatment explicit.
    rows = []
    type_values = sorted(x for x in h.type_norm.dropna().unique())
    for geoid, group in h.groupby("GEOID", sort=True):
        opened = group[group.status_norm.eq("OPEN")]
        closed = group[group.status_norm.eq("CLOSED")]
        row = {
            "GEOID": geoid,
            "hospitals_recorded": int(len(group)),
            "hospitals_open": int(len(opened)),
            "hospitals_closed": int(len(closed)),
            "hospitals_other_status": int((~group.status_norm.isin(["OPEN", "CLOSED"])).sum()),
            "beds_recorded_sum_known": float(group.beds_num.sum()),
            "beds_open_sum_known": float(opened.beds_num.sum()),
            "hospital_records_with_beds": int(group.beds_num.notna().sum()),
            "hospital_records_missing_beds": int(group.beds_num.isna().sum()),
            "open_hospital_records_with_beds": int(opened.beds_num.notna().sum()),
            "open_hospital_records_missing_beds": int(opened.beds_num.isna().sum()),
            "open_trauma_level_i": int((opened.trauma_norm == "LEVEL I").sum()),
            "open_trauma_level_ii": int((opened.trauma_norm == "LEVEL II").sum()),
            "open_trauma_level_iii": int((opened.trauma_norm == "LEVEL III").sum()),
            "open_trauma_level_iv": int((opened.trauma_norm == "LEVEL IV").sum()),
            "open_trauma_unspecified_or_missing": int((~opened.trauma_norm.isin(["LEVEL I", "LEVEL II", "LEVEL III", "LEVEL IV"])).sum()),
            "open_helipad_yes": int((opened.helipad_norm == "Y").sum()),
            "open_helipad_no": int((opened.helipad_norm == "N").sum()),
            "open_helipad_unspecified_or_missing": int((~opened.helipad_norm.isin(["Y", "N"])).sum()),
        }
        for typ in type_values:
            key = slug(typ)
            row[f"hospitals_type_{key}_recorded"] = int((group.type_norm == typ).sum())
            row[f"hospitals_type_{key}_open"] = int((opened.type_norm == typ).sum())
        rows.append(row)
    stats = pd.DataFrame(rows)
    out = counties.merge(stats, on="GEOID", how="left", validate="one_to_one")
    metric_cols = [c for c in stats.columns if c != "GEOID"]
    out[metric_cols] = out[metric_cols].fillna(0)
    # Consistent integer data types for count fields.
    count_cols = [c for c in metric_cols if c not in {"beds_recorded_sum_known", "beds_open_sum_known"}]
    out[count_cols] = out[count_cols].astype("int64")
    out["beds_per_100k_population_open_known"] = (
        out["beds_open_sum_known"] / out["population_2024"] * 100000
    )
    out["open_hospitals_per_100k_population"] = (
        out["hospitals_open"] / out["population_2024"] * 100000
    )
    out.insert(1, "state", "TX")
    out = out.sort_values("GEOID").reset_index(drop=True)

    if len(out) != 254 or out.GEOID.nunique() != 254:
        raise ValueError(f"Expected 254 unique Texas counties, got {len(out)}")
    if int(out.population_2024.sum()) <= 0:
        raise ValueError("Invalid Texas population total")

    # CSV is an attribute table (no geometry); GPKG has the matching polygon features.
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "tx_county_services.csv"
    gpkg_path = output_dir / "tx_county_services.gpkg"
    out.to_csv(csv_path, index=False, float_format="%.6f", encoding="utf-8")

    geom = gpd.GeoDataFrame.from_features(tx_features, crs="EPSG:4326")
    geom = geom.rename(columns={"NAME": "boundary_name"})
    geom["GEOID"] = geom["GEOID"].map(fips5)
    # Retain only the attributes provided in the joined county table.
    geom = geom[["GEOID", "geometry"]].merge(out, on="GEOID", how="inner", validate="one_to_one")
    geom = gpd.GeoDataFrame(geom, geometry="geometry", crs="EPSG:4326")
    geom = geom.sort_values("GEOID")
    if len(geom) != 254 or geom.geometry.is_empty.any():
        raise ValueError("GPKG geometry validation failed")
    if gpkg_path.exists():
        gpkg_path.unlink()
    geom.to_file(gpkg_path, layer="tx_county_services", driver="GPKG", index=False)
    print(f"Wrote {len(out)} counties to {csv_path} and {gpkg_path}")
    print(f"Texas 2024 population total: {int(out.population_2024.sum()):,}; "
          f"recorded hospital rows: {int(out.hospitals_recorded.sum()):,}; "
          f"open recorded rows: {int(out.hospitals_open.sum()):,}")


def main() -> None:
    here = Path(__file__).resolve().parent
    default_data = Path(os.environ.get("AGENT_DATA_DIR", here.parent / "input"))
    default_output = Path(os.environ.get("AGENT_WORKSPACE", here))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=default_data)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    args = parser.parse_args()
    build(args.data_dir, args.output_dir)

if __name__ == "__main__":
    main()
'''
open(w+'/build_services.py','w').write(script)
print(w+'/build_services.py')