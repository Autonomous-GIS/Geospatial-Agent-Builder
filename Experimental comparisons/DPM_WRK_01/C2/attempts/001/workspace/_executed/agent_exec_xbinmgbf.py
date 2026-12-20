from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Build Texas county hospital-inventory summaries joined to 2024 population.

Inputs (immutable): hospitals.csv, county_population.csv, counties.geojson.
Default input directory is AGENT_DATA_DIR; outputs default beside this script.
Only Texas (state FIPS 48) is retained. Hospitals are aggregated by the
source county_fips, not geocoded coordinates. Each source hospital row is
counted once; no deduplication beyond requiring unique hospital_id is done.
See skill_task_state.json for source profile, definitions, caveats, and checks.
"""
from __future__ import annotations
import argparse
import os
import re
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

STATE_FIPS = "48"
STATE_ABBR = "TX"
LAYER = "tx_county_services"


def safe_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path,
                        default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    inp, out = args.input_dir, args.output_dir
    out.mkdir(parents=True, exist_ok=True)

    # Read key codes as strings where possible to preserve leading zeroes.
    hospitals = pd.read_csv(inp / "hospitals.csv", dtype={"state": "string"})
    pop = pd.read_csv(inp / "county_population.csv", dtype={"GEOID": "string"})
    counties = gpd.read_file(inp / "counties.geojson")

    required_h = {"hospital_id", "state", "county_fips", "beds", "type", "status", "staff", "trauma", "helipad", "source"}
    required_p = {"GEOID", "state_fips", "state_name", "county_name", "population_2024"}
    required_g = {"GEOID", "STATEFP", "NAME", "geometry"}
    for label, frame, required in (("hospitals", hospitals, required_h), ("population", pop, required_p), ("counties", counties, required_g)):
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{label} missing required fields: {sorted(missing)}")

    hospitals = hospitals.loc[hospitals.state.str.upper().eq(STATE_ABBR)].copy()
    pop["GEOID"] = pop.GEOID.astype("string").str.zfill(5)
    counties["GEOID"] = counties.GEOID.astype("string").str.zfill(5)
    counties["STATEFP"] = counties.STATEFP.astype("string").str.zfill(2)
    hospitals["county_fips"] = hospitals.county_fips.astype("Int64").astype("string").str.zfill(5)
    pop_tx = pop.loc[pop.state_fips.astype("string").str.zfill(2).eq(STATE_FIPS)].copy()
    pop_tx = pop_tx.loc[pop_tx.state_name.str.casefold().eq("texas")].copy()
    geo_tx = counties.loc[counties.STATEFP.eq(STATE_FIPS)].copy()

    if hospitals.hospital_id.duplicated().any():
        raise ValueError("Texas hospital_id values are not unique; investigate before aggregation")
    if pop_tx.GEOID.duplicated().any() or geo_tx.GEOID.duplicated().any():
        raise ValueError("Duplicate county GEOID in population or boundary data")
    if len(pop_tx) != 254 or len(geo_tx) != 254:
        raise ValueError(f"Expected 254 Texas counties; got population={len(pop_tx)}, geometry={len(geo_tx)}")
    pop_keys, geo_keys = set(pop_tx.GEOID), set(geo_tx.GEOID)
    if pop_keys != geo_keys:
        raise ValueError(f"Population/boundary county key mismatch: pop-only={sorted(pop_keys-geo_keys)}, geo-only={sorted(geo_keys-pop_keys)}")
    unknown_hosp = set(hospitals.county_fips.dropna()) - pop_keys
    if unknown_hosp:
        raise ValueError(f"Texas hospital county FIPS absent from Texas population file: {sorted(unknown_hosp)}")
    if hospitals.county_fips.isna().any():
        raise ValueError("Texas hospital rows have missing county FIPS")
    if pop_tx.population_2024.isna().any() or (pop_tx.population_2024 <= 0).any():
        raise ValueError("Missing or non-positive 2024 county population")
    if geo_tx.crs is None:
        raise ValueError("County GeoJSON has no CRS; do not guess or assign one silently")
    if not geo_tx.geometry.is_valid.all() or geo_tx.geometry.is_empty.any():
        raise ValueError("Invalid or empty county geometry found")

    # Normalize only categorical labels; source records are otherwise untouched.
    hospitals["status_norm"] = hospitals.status.astype("string").str.strip().str.upper()
    hospitals["type_norm"] = hospitals.type.astype("string").str.strip().str.upper()
    hospitals["trauma_norm"] = hospitals.trauma.astype("string").str.strip().str.upper()
    hospitals["helipad_norm"] = hospitals.helipad.astype("string").str.strip().str.upper()
    types = sorted(hospitals.type_norm.dropna().unique())
    trauma_levels = sorted(hospitals.trauma_norm.dropna().unique())
    status_values = set(hospitals.status_norm.dropna().unique())
    if not status_values.issubset({"OPEN", "CLOSED"}):
        raise ValueError(f"Unexpected hospital status labels: {sorted(status_values - {'OPEN','CLOSED'})}")

    records = []
    for geoid in sorted(pop_keys):
        h = hospitals.loc[hospitals.county_fips.eq(geoid)]
        opened = h.loc[h.status_norm.eq("OPEN")]
        closed = h.loc[h.status_norm.eq("CLOSED")]
        rec = {
            "GEOID": geoid,
            "hospital_count": int(len(h)),
            "open_hospital_count": int(len(opened)),
            "closed_hospital_count": int(len(closed)),
            "hospital_status_unknown_count": int(h.status_norm.isna().sum()),
            "beds_reporting_hospital_count": int(h.beds.notna().sum()),
            "open_beds_reporting_hospital_count": int(opened.beds.notna().sum()),
            # A no-facility/no-open-facility county has zero inventory; if facilities
            # exist but all bed values are missing, retain unknown (NA), not zero.
            "beds_reported_all_hospitals": (0.0 if h.empty else (float(h.beds.sum()) if h.beds.notna().any() else np.nan)),
            "beds_reported_open_hospitals": (0.0 if opened.empty else (float(opened.beds.sum()) if opened.beds.notna().any() else np.nan)),
            "staff_reporting_hospital_count": int(h.staff.notna().sum()),
            "staff_reported_total": (0.0 if h.empty else (float(h.staff.sum()) if h.staff.notna().any() else np.nan)),
            "trauma_level_recorded_open_count": int(opened.trauma_norm.notna().sum()),
            "open_trauma_level_unknown_count": int(opened.trauma_norm.isna().sum()),
            "open_helipad_yes_count": int(opened.helipad_norm.eq("Y").sum()),
            "open_helipad_no_count": int(opened.helipad_norm.eq("N").sum()),
            "open_helipad_unknown_count": int(opened.helipad_norm.isna().sum()),
            "hospital_source_urls": ";".join(sorted(h.source.dropna().astype(str).unique())) if len(h) else pd.NA,
        }
        for typ in types:
            suffix = safe_name(typ)
            rec[f"hospital_type_{suffix}_count"] = int(h.type_norm.eq(typ).sum())
            rec[f"open_hospital_type_{suffix}_count"] = int(opened.type_norm.eq(typ).sum())
        for level in trauma_levels:
            suffix = safe_name(level)
            rec[f"open_trauma_{suffix}_count"] = int(opened.trauma_norm.eq(level).sum())
        records.append(rec)
    agg = pd.DataFrame.from_records(records)

    # One-to-one stable-key joins; retain every county boundary and population row.
    attrs = pop_tx[["GEOID", "county_name", "population_2024"]].merge(
        agg, on="GEOID", how="left", validate="one_to_one")
    if len(attrs) != 254 or attrs.GEOID.nunique() != 254:
        raise AssertionError("County aggregation merge changed expected row/key count")
    # Counts are genuinely zero for counties with no matching facility rows.
    count_cols = [c for c in agg.columns if c.endswith("_count") or c in {
        "hospital_count", "open_hospital_count", "closed_hospital_count",
        "hospital_status_unknown_count", "beds_reporting_hospital_count",
        "open_beds_reporting_hospital_count", "staff_reporting_hospital_count"}]
    for col in count_cols:
        attrs[col] = attrs[col].fillna(0).astype("int64")
    attrs["recorded_open_beds_per_10000_population"] = (
        attrs.beds_reported_open_hospitals / attrs.population_2024 * 10000
    )
    # For no open hospitals, bed count is explicitly zero; for open hospitals
    # with all bed counts missing, both bed totals and the rate remain NA.
    gdf = geo_tx[["GEOID", "geometry"]].merge(attrs, on="GEOID", how="left", validate="one_to_one")
    gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=geo_tx.crs)
    if len(gdf) != 254 or gdf.GEOID.nunique() != 254 or gdf.geometry.is_empty.any():
        raise AssertionError("Final county geometry output failed cardinality/geometry checks")
    if not (gdf.hospital_count.sum() == len(hospitals)):
        raise AssertionError("Aggregated hospital counts do not reconcile to Texas source rows")
    if not (gdf.population_2024.sum() == pop_tx.population_2024.sum()):
        raise AssertionError("Population total changed during join")

    # CSV deliberately excludes geometry; GPKG carries the same attributes + polygons.
    csv_cols = [c for c in attrs.columns if c != "geometry"]
    attrs[csv_cols].sort_values("GEOID").to_csv(out / "tx_county_services.csv", index=False, na_rep="")
    gdf.sort_values("GEOID").to_file(out / "tx_county_services.gpkg", layer=LAYER, driver="GPKG", index=False)
    print(f"Wrote {out/'tx_county_services.csv'} ({len(attrs)} counties)")
    print(f"Wrote {out/'tx_county_services.gpkg'} layer={LAYER} ({len(gdf)} counties; CRS={gdf.crs})")
    print(f"Texas hospital rows aggregated={len(hospitals)}; open={int(gdf.open_hospital_count.sum())}; closed={int(gdf.closed_hospital_count.sum())}; 2024 population={int(gdf.population_2024.sum())}")

if __name__ == "__main__":
    main()
'''
(ws/'build_services.py').write_text(script)
print(ws/'build_services.py',len(script))