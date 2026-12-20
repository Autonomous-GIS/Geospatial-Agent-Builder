import os
w=os.environ['AGENT_WORKSPACE']; os.makedirs(w,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""County-level Arizona OPEN hospital and recorded-bed reporting.

Usage: python analysis.py [--input-dir PATH] [--output PATH]
Defaults use AGENT_DATA_DIR and AGENT_WORKSPACE when set.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import pandas as pd

COUNTY_FIELDS = [
    "row_type", "county_fips", "county_name", "population_2024",
    "hospital_records_all_statuses", "open_hospital_count", "closed_hospital_count",
    "open_hospitals_with_known_beds", "open_hospitals_with_unknown_beds",
    "open_known_beds", "open_known_beds_per_1000_residents",
]

def county_code(value) -> str:
    """Normalize a county FIPS/GEOID value to its five-character string."""
    if pd.isna(value):
        raise ValueError("Null county identifier")
    s = str(value).strip()
    if s.endswith(".0"):
        s = s[:-2]
    if not s.isdigit() or len(s) > 5:
        raise ValueError(f"Invalid county identifier: {value!r}")
    return s.zfill(5)

def build_report(input_dir: Path) -> pd.DataFrame:
    hospitals = pd.read_csv(input_dir / "hospitals.csv", dtype={"state": "string", "status": "string"})
    population = pd.read_csv(input_dir / "county_population.csv", dtype={"GEOID": "string"})
    required_h = {"hospital_id", "state", "county_fips", "status", "beds"}
    required_p = {"GEOID", "county_name", "state_name", "population_2024"}
    if not required_h.issubset(hospitals.columns):
        raise ValueError(f"hospitals.csv missing fields: {sorted(required_h-set(hospitals.columns))}")
    if not required_p.issubset(population.columns):
        raise ValueError(f"county_population.csv missing fields: {sorted(required_p-set(population.columns))}")

    # The requested geography is Arizona only; normalize keys and labels before joins.
    population["_fips"] = population.GEOID.map(county_code)
    az_pop = population.loc[
        population.state_name.astype(str).str.strip().str.casefold().eq("arizona")
    ].copy()
    if az_pop.empty or az_pop["_fips"].duplicated().any():
        raise ValueError("Arizona population roster is empty or has duplicate county GEOIDs")
    az_pop["population_2024"] = pd.to_numeric(az_pop.population_2024, errors="raise")
    if az_pop.population_2024.isna().any() or (az_pop.population_2024 <= 0).any():
        raise ValueError("Arizona populations must be present and positive")
    az_pop["county_name"] = az_pop.county_name.astype(str).str.strip().str.replace(r"\\s+County$", "", regex=True)

    hospitals["_state"] = hospitals.state.astype(str).str.strip().str.upper()
    az = hospitals.loc[hospitals._state.eq("AZ")].copy()
    az["_fips"] = az.county_fips.map(county_code)
    az["_status"] = az.status.astype(str).str.strip().str.upper()
    if az.hospital_id.isna().any() or az.hospital_id.duplicated().any():
        raise ValueError("Arizona hospital_id must be non-null and unique (one row per facility)")
    unexpected = sorted(set(az._status) - {"OPEN", "CLOSED"})
    if unexpected:
        raise ValueError(f"Unexpected Arizona status values; resolve for auditable accounting: {unexpected}")
    outside_roster = sorted(set(az._fips) - set(az_pop._fips))
    if outside_roster:
        raise ValueError(f"Arizona hospital county FIPS absent from population roster: {outside_roster}")

    # Missing beds are unknown, not zero. Reject implausible numeric values instead of hiding them.
    az["beds"] = pd.to_numeric(az.beds, errors="coerce")
    known_beds = az.beds.dropna()
    if not known_beds.map(lambda x: pd.notna(x) and float(x) >= 0 and float(x).is_integer()).all():
        raise ValueError("Recorded bed capacities must be nonnegative whole numbers or missing")
    op = az.loc[az._status.eq("OPEN")].copy()
    closed = az.loc[az._status.eq("CLOSED")].copy()
    op["_known"] = op.beds.notna()
    op["_known_bed_value"] = op.beds.fillna(0)
    agg = op.groupby("_fips", as_index=False).agg(
        open_hospital_count=("hospital_id", "size"),
        open_hospitals_with_known_beds=("_known", "sum"),
        open_known_beds=("_known_bed_value", "sum"),
    )
    closed_agg = closed.groupby("_fips").size().rename("closed_hospital_count")
    all_agg = az.groupby("_fips").size().rename("hospital_records_all_statuses")
    result = az_pop[["_fips", "county_name", "population_2024"]].merge(
        agg, on="_fips", how="left", validate="one_to_one"
    ).merge(all_agg, on="_fips", how="left", validate="one_to_one").merge(
        closed_agg, on="_fips", how="left", validate="one_to_one"
    )
    count_cols = ["open_hospital_count", "open_hospitals_with_known_beds", "hospital_records_all_statuses", "closed_hospital_count"]
    result[count_cols] = result[count_cols].fillna(0).astype("int64")
    result["open_hospitals_with_unknown_beds"] = result.open_hospital_count - result.open_hospitals_with_known_beds
    result["open_known_beds"] = result.open_known_beds.fillna(0).astype("int64")
    result["open_known_beds_per_1000_residents"] = result.open_known_beds / result.population_2024 * 1000
    result = result.rename(columns={"_fips": "county_fips"})
    result.insert(0, "row_type", "COUNTY")

    # A statewide row makes the reconciliation inspectable in the same deliverable.
    # Recompute the statewide rate from summed known beds and population, never mean county rates.
    state = {
        "row_type": "STATEWIDE", "county_fips": "", "county_name": "Arizona",
        "population_2024": int(result.population_2024.sum()),
        "hospital_records_all_statuses": int(len(az)),
        "open_hospital_count": int(op.shape[0]),
        "closed_hospital_count": int(closed.shape[0]),
        "open_hospitals_with_known_beds": int(op.beds.notna().sum()),
        "open_hospitals_with_unknown_beds": int(op.beds.isna().sum()),
        "open_known_beds": int(op.beds.sum()),
        "open_known_beds_per_1000_residents": float(op.beds.sum() / result.population_2024.sum() * 1000),
    }
    out = pd.concat([result[COUNTY_FIELDS], pd.DataFrame([state], columns=COUNTY_FIELDS)], ignore_index=True)

    # Accounting assertions: no duplicate or unallocated facility records, and all rows reconcile.
    assert int(result.hospital_records_all_statuses.sum()) == len(az)
    assert int(result.open_hospital_count.sum()) == len(op)
    assert int(result.closed_hospital_count.sum()) == len(closed)
    assert int(result.open_hospitals_with_known_beds.sum()) == int(op.beds.notna().sum())
    assert int(result.open_hospitals_with_unknown_beds.sum()) == int(op.beds.isna().sum())
    assert int(result.open_known_beds.sum()) == int(op.beds.sum())
    assert result.county_fips.nunique() == len(az_pop)
    return out

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "Data")))
    parser.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv")
    args = parser.parse_args()
    report = build_report(args.input_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.output, index=False, float_format="%.6f")
    print(f"Wrote {len(report)-1} county rows plus statewide reconciliation to {args.output}")
    print(report.iloc[-1].to_string())

if __name__ == "__main__":
    main()
'''
open(w+'/analysis.py','w').write(script)
print(w+'/analysis.py')