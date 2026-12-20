import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build county-level Arizona recorded-OPEN hospital / bed-capacity report.

Reads hospitals.csv and county_population.csv from --data-dir (or AGENT_DATA_DIR),
then writes results.csv to --output-dir (or AGENT_WORKSPACE). Inputs are not modified.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import pandas as pd

OUTPUT_COLUMNS = [
    "geography_level", "county", "county_fips", "population_2024",
    "recorded_hospital_records", "closed_hospital_records",
    "recorded_open_hospital_count", "open_hospitals_with_known_beds",
    "open_hospitals_with_unknown_beds", "known_bed_capacity",
    "known_beds_per_1000_residents",
]

def build(data_dir: Path) -> pd.DataFrame:
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    population = pd.read_csv(data_dir / "county_population.csv", dtype={"GEOID": str})
    required_h = {"hospital_id", "state", "county_fips", "status", "beds"}
    required_p = {"GEOID", "state_fips", "county_fips", "county_name", "population_2024"}
    if missing := required_h.difference(hospitals.columns):
        raise ValueError(f"hospitals.csv missing columns: {sorted(missing)}")
    if missing := required_p.difference(population.columns):
        raise ValueError(f"county_population.csv missing columns: {sorted(missing)}")

    az = hospitals.loc[hospitals["state"].astype("string").str.strip().str.upper().eq("AZ")].copy()
    az["status"] = az["status"].astype("string").str.strip().str.upper()
    if az["hospital_id"].duplicated().any():
        raise ValueError("Duplicate hospital_id among Arizona records; resolve before aggregation")
    if az["status"].isna().any() or not set(az["status"].unique()).issubset({"OPEN", "CLOSED"}):
        raise ValueError("Arizona status contains missing or unrecognized values; accounting not exhaustive")
    beds = pd.to_numeric(az["beds"], errors="coerce")
    if (beds.dropna() < 0).any():
        raise ValueError("Negative bed value found")
    if not ((beds.dropna() % 1) == 0).all():
        raise ValueError("Non-integer bed value found; inspect source units")
    az["beds"] = beds
    az["county_fips"] = pd.to_numeric(az["county_fips"], errors="raise").astype(int)

    pop = population.loc[pd.to_numeric(population["state_fips"], errors="coerce").eq(4)].copy()
    pop["county_fips"] = pd.to_numeric(pop["county_fips"], errors="raise").astype(int)
    if pop["county_fips"].duplicated().any():
        raise ValueError("Duplicate Arizona county in population table")
    if pop["population_2024"].isna().any() or (pop["population_2024"] <= 0).any():
        raise ValueError("Missing or nonpositive Arizona population")
    pop_fips = set(pop["county_fips"])
    unmatched = set(az["county_fips"]) - pop_fips
    if unmatched:
        raise ValueError(f"Arizona hospital records have unmatched county FIPS: {sorted(unmatched)}")

    # Population table is the county universe, retaining counties with no records.
    rows = []
    for r in pop.sort_values("county_fips").itertuples(index=False):
        c = az.loc[az["county_fips"].eq(r.county_fips)]
        opened = c.loc[c["status"].eq("OPEN")]
        n_open = len(opened)
        known_n = int(opened["beds"].notna().sum())
        unknown_n = int(opened["beds"].isna().sum())
        known_beds = int(opened["beds"].sum())
        rows.append({
            "geography_level": "county", "county": str(r.county_name).removesuffix(" County"),
            "county_fips": f"{int(r.county_fips):05d}", "population_2024": int(r.population_2024),
            "recorded_hospital_records": int(len(c)),
            "closed_hospital_records": int(c["status"].eq("CLOSED").sum()),
            "recorded_open_hospital_count": int(n_open),
            "open_hospitals_with_known_beds": known_n,
            "open_hospitals_with_unknown_beds": unknown_n,
            "known_bed_capacity": known_beds,
            "known_beds_per_1000_residents": round(known_beds / int(r.population_2024) * 1000, 4),
        })

    county_df = pd.DataFrame(rows)
    # Explicit, additive statewide row provides an auditable reconciliation.
    total_pop = int(county_df["population_2024"].sum())
    sums = {col: int(county_df[col].sum()) for col in [
        "recorded_hospital_records", "closed_hospital_records", "recorded_open_hospital_count",
        "open_hospitals_with_known_beds", "open_hospitals_with_unknown_beds", "known_bed_capacity"]}
    state_row = {
        "geography_level": "statewide", "county": "Arizona", "county_fips": "",
        "population_2024": total_pop, **sums,
        "known_beds_per_1000_residents": round(sums["known_bed_capacity"] / total_pop * 1000, 4),
    }
    result = pd.concat([county_df, pd.DataFrame([state_row])], ignore_index=True)[OUTPUT_COLUMNS]

    # Internal reconciliation assertions: every AZ record is either open or closed;
    # every open record has exactly known or unknown bed capacity.
    assert sums["recorded_hospital_records"] == sums["recorded_open_hospital_count"] + sums["closed_hospital_records"]
    assert sums["recorded_open_hospital_count"] == sums["open_hospitals_with_known_beds"] + sums["open_hospitals_with_unknown_beds"]
    assert sums["known_bed_capacity"] == int(az.loc[az["status"].eq("OPEN"), "beds"].sum())
    assert len(county_df) == len(pop)
    return result

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=os.environ.get("AGENT_DATA_DIR"))
    parser.add_argument("--output-dir", type=Path, default=os.environ.get("AGENT_WORKSPACE"))
    args = parser.parse_args()
    if args.data_dir is None or args.output_dir is None:
        parser.error("set AGENT_DATA_DIR and AGENT_WORKSPACE, or pass --data-dir and --output-dir")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = build(args.data_dir)
    output = args.output_dir / "results.csv"
    result.to_csv(output, index=False, na_rep="")
    print(f"Wrote {output} ({len(result)-1} counties + statewide); statewide row: "
          f"{result.iloc[-1]['recorded_open_hospital_count']} open, "
          f"{result.iloc[-1]['known_bed_capacity']} known beds")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote',len(script.splitlines()),'lines')