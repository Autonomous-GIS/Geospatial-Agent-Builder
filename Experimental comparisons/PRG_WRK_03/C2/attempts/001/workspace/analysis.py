#!/usr/bin/env python3
"""Aggregate recorded Arizona OPEN hospital listings by county.

Uses county FIPS as the source geographic key (no geocoding/interpolation).
Inputs are read-only; results.csv is written to --output (default workspace).
"""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
import numpy as np
import pandas as pd


def aggregate(data_dir: Path) -> pd.DataFrame:
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    population_all = pd.read_csv(data_dir / "county_population.csv")
    required_h = {"hospital_id", "state", "county_fips", "beds", "status"}
    required_p = {"GEOID", "state_fips", "county_name", "state_name", "population_2024"}
    if missing := required_h - set(hospitals.columns):
        raise ValueError(f"hospitals.csv missing required columns: {sorted(missing)}")
    if missing := required_p - set(population_all.columns):
        raise ValueError(f"county_population.csv missing required columns: {sorted(missing)}")
    if hospitals.hospital_id.isna().any() or hospitals.hospital_id.duplicated().any():
        raise ValueError("hospital_id must be non-null and unique (one source record per ID)")
    if population_all.GEOID.isna().any() or population_all.GEOID.duplicated().any():
        raise ValueError("GEOID must be non-null and unique")

    hospitals["county_fips"] = pd.to_numeric(hospitals.county_fips, errors="raise").astype("int64")
    hospitals["beds"] = pd.to_numeric(hospitals.beds, errors="raise")
    if (hospitals.beds.dropna() < 0).any() or not np.isfinite(hospitals.beds.dropna()).all():
        raise ValueError("bed values must be finite and nonnegative when reported")
    if not np.equal(hospitals.beds.dropna() % 1, 0).all():
        raise ValueError("reported bed capacities must be whole numbers")
    population = population_all.loc[population_all.state_fips.eq(4)].copy()
    if not population.state_name.eq("Arizona").all():
        raise ValueError("Arizona state_fips/name mismatch")
    population["GEOID"] = pd.to_numeric(population.GEOID, errors="raise").astype("int64")
    population["population_2024"] = pd.to_numeric(population.population_2024, errors="raise")
    if population.population_2024.isna().any() or (population.population_2024 <= 0).any():
        raise ValueError("Arizona population denominators must be present and positive")
    if not np.equal(population.population_2024 % 1, 0).all():
        raise ValueError("population denominators must be whole numbers")
    if population.GEOID.duplicated().any():
        raise ValueError("Arizona county GEOIDs are not unique")

    az = hospitals.loc[hospitals.state.eq("AZ")].copy()
    if az.empty:
        raise ValueError("No Arizona hospital records found")
    if az.county_fips.isna().any():
        raise ValueError("Arizona hospital record has missing county FIPS")
    target_ids = set(population.GEOID.astype(int))
    unmatched = sorted(set(az.county_fips.astype(int)) - target_ids)
    if unmatched:
        raise ValueError(f"Arizona hospital county FIPS not in population geography: {unmatched}")

    # Confirm the attribute geography universe agrees with supplied county polygons.
    boundary_path = data_dir / "counties.geojson"
    if boundary_path.exists():
        with boundary_path.open() as f:
            gj = json.load(f)
        boundary_ids = {int(x["properties"]["GEOID"]) for x in gj["features"]
                        if x.get("properties", {}).get("STATEFP") == "04"}
        if boundary_ids != target_ids:
            raise ValueError(f"Arizona population/boundary county IDs differ: "
                             f"population-only={sorted(target_ids-boundary_ids)}, "
                             f"boundary-only={sorted(boundary_ids-target_ids)}")

    # Counts are records with status exactly OPEN/CLOSED, not unique patients or encounters.
    az["is_open"] = az.status.eq("OPEN")
    az["is_closed"] = az.status.eq("CLOSED")
    az["is_other_status"] = ~(az.is_open | az.is_closed)
    az_open = az.loc[az.is_open].copy()
    az_open["beds_known"] = az_open.beds.notna()
    grp = az.groupby("county_fips", sort=False)
    inv = pd.DataFrame({
        "hospital_records": grp.size(),
        "recorded_open_hospital_count": grp.is_open.sum(),
        "recorded_closed_hospital_count": grp.is_closed.sum(),
        "other_or_missing_status_count": grp.is_other_status.sum(),
    })
    og = az_open.groupby("county_fips", sort=False)
    op = pd.DataFrame({
        "open_hospitals_with_known_beds": og.beds_known.sum(),
        "open_hospitals_with_unknown_beds": og.beds_known.apply(lambda s: (~s).sum()),
        "known_open_beds": og.beds.sum(min_count=1),
    })
    base = population.set_index("GEOID")[["county_name", "population_2024"]]
    out = base.join(inv, how="left").join(op, how="left").fillna({
        "hospital_records": 0, "recorded_open_hospital_count": 0,
        "recorded_closed_hospital_count": 0, "other_or_missing_status_count": 0,
        "open_hospitals_with_known_beds": 0, "open_hospitals_with_unknown_beds": 0,
        "known_open_beds": 0,
    }).reset_index(names="county_fips")
    # No OPEN records means known bed sum is zero, not missing. Unknown capacity remains a count,
    # because the number of missing beds themselves is not observable.
    int_cols = ["population_2024", "hospital_records", "recorded_open_hospital_count",
                "recorded_closed_hospital_count", "other_or_missing_status_count",
                "open_hospitals_with_known_beds", "open_hospitals_with_unknown_beds", "known_open_beds"]
    out[int_cols] = out[int_cols].astype("int64")
    out["known_open_beds_per_1000_residents"] = out.known_open_beds / out.population_2024 * 1000
    out["geography_type"] = "COUNTY"
    out["county_fips"] = out.county_fips.map(lambda x: f"{int(x):05d}")
    out = out.rename(columns={"county_name": "county_name", "population_2024": "population_2024"})

    # Add statewide accounting row; rate is recomputed from statewide totals, never averaged.
    totals = {
        "county_fips": "", "county_name": "Arizona", "population_2024": int(population.population_2024.sum()),
        "hospital_records": int(len(az)),
        "recorded_open_hospital_count": int(az.is_open.sum()),
        "recorded_closed_hospital_count": int(az.is_closed.sum()),
        "other_or_missing_status_count": int(az.is_other_status.sum()),
        "open_hospitals_with_known_beds": int(az_open.beds.notna().sum()),
        "open_hospitals_with_unknown_beds": int(az_open.beds.isna().sum()),
        "known_open_beds": int(az_open.beds.sum()),
        "known_open_beds_per_1000_residents": float(az_open.beds.sum() / population.population_2024.sum() * 1000),
        "geography_type": "STATEWIDE",
    }
    columns = ["geography_type", "county_fips", "county_name", "population_2024", "hospital_records",
               "recorded_open_hospital_count", "recorded_closed_hospital_count", "other_or_missing_status_count",
               "open_hospitals_with_known_beds", "open_hospitals_with_unknown_beds", "known_open_beds",
               "known_open_beds_per_1000_residents"]
    out = pd.concat([out[columns], pd.DataFrame([totals])[columns]], ignore_index=True)
    # Invariants / audit gates.
    assert len(out) == len(population) + 1
    assert out.loc[out.geography_type.eq("COUNTY"), "county_fips"].is_unique
    county = out[out.geography_type.eq("COUNTY")]
    for c in ["hospital_records", "recorded_open_hospital_count", "recorded_closed_hospital_count",
              "other_or_missing_status_count", "open_hospitals_with_known_beds",
              "open_hospitals_with_unknown_beds", "known_open_beds"]:
        assert county[c].sum() == totals[c], f"County/state total mismatch for {c}"
    assert totals["hospital_records"] == totals["recorded_open_hospital_count"] + totals["recorded_closed_hospital_count"] + totals["other_or_missing_status_count"]
    assert totals["recorded_open_hospital_count"] == totals["open_hospitals_with_known_beds"] + totals["open_hospitals_with_unknown_beds"]
    # Independent hand-check against raw rows for Maricopa, including numerator/denominator/rate.
    m = out.loc[out.county_fips.eq("04013")].iloc[0]
    raw_m = az_open.loc[az_open.county_fips.eq(4013)]
    pop_m = population.loc[population.GEOID.eq(4013), "population_2024"].iloc[0]
    assert m.recorded_open_hospital_count == len(raw_m)
    assert m.known_open_beds == raw_m.beds.sum()
    assert np.isclose(m.known_open_beds_per_1000_residents, raw_m.beds.sum()/pop_m*1000)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv")
    args = parser.parse_args()
    result = aggregate(args.data_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, float_format="%.6f")
    state = result.loc[result.geography_type.eq("STATEWIDE")].iloc[0]
    print(f"Wrote {args.output}: {len(result)-1} counties + statewide; "
          f"AZ records={state.hospital_records}, OPEN={state.recorded_open_hospital_count}, "
          f"CLOSED={state.recorded_closed_hospital_count}, known beds={state.known_open_beds}, "
          f"unknown-bed OPEN facilities={state.open_hospitals_with_unknown_beds}")

if __name__ == "__main__":
    main()
