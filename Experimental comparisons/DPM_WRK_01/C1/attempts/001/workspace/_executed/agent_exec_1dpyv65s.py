import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Build a Texas county hospital-services dataset from local input files.

Inputs (read-only, under AGENT_DATA_DIR): hospitals.csv,
county_population.csv, counties.geojson. Outputs are written to
AGENT_WORKSPACE (or this script's directory when that variable is unset).

The hospital source is treated as facility-level records, not utilization.
All facility/type/status/helipad/trauma counts include records regardless of
status unless a field explicitly says open. Bed sums are sums of nonmissing
reported values; companion counts make missingness visible. Staff is omitted
because the provided field is entirely missing for Texas records.
"""
from __future__ import annotations

import os
from pathlib import Path

import geopandas as gpd
import pandas as pd


TYPE_LEVELS = [
    "GENERAL ACUTE CARE", "LONG TERM CARE", "PSYCHIATRIC",
    "REHABILITATION", "CRITICAL ACCESS", "SPECIAL", "CHILDREN",
    "MILITARY", "WOMEN",
]
TRAUMA_LEVELS = ["LEVEL I", "LEVEL II", "LEVEL III", "LEVEL IV"]


def main() -> None:
    data_dir = Path(os.environ["AGENT_DATA_DIR"])
    out_dir = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
    out_dir.mkdir(parents=True, exist_ok=True)

    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    population = pd.read_csv(
        data_dir / "county_population.csv",
        dtype={"GEOID": "string", "county_fips": "string"},
    )
    counties = gpd.read_file(data_dir / "counties.geojson")

    # Standardize to five-character county GEOID strings so leading zeroes are
    # retained and joins never depend on county names.
    population["GEOID"] = population["GEOID"].str.zfill(5)
    population = population.loc[population["state_name"].eq("Texas")].copy()
    if population["GEOID"].duplicated().any():
        raise ValueError("Texas population input has duplicate GEOIDs")
    if len(population) != 254:
        raise ValueError(f"Expected 254 Texas counties in population input; got {len(population)}")

    tx_hosp = hospitals.loc[hospitals["state"].eq("TX")].copy()
    tx_hosp["GEOID"] = pd.to_numeric(tx_hosp["county_fips"], errors="coerce").astype("Int64").astype("string").str.zfill(5)
    if tx_hosp["GEOID"].isna().any() or not tx_hosp["GEOID"].str.startswith("48").all():
        raise ValueError("Texas hospital rows contain missing or non-Texas county FIPS")
    if not set(tx_hosp["GEOID"]).issubset(set(population["GEOID"])):
        raise ValueError("Some hospital county GEOIDs do not match Texas population records")

    # Base facility counts and reported-bed summaries.
    tx_hosp["beds"] = pd.to_numeric(tx_hosp["beds"], errors="coerce")
    tx_hosp["status_norm"] = tx_hosp["status"].fillna("").astype(str).str.strip().str.upper()
    tx_hosp["type_norm"] = tx_hosp["type"].fillna("").astype(str).str.strip().str.upper()
    tx_hosp["trauma_norm"] = tx_hosp["trauma"].fillna("").astype(str).str.strip().str.upper()
    tx_hosp["helipad_norm"] = tx_hosp["helipad"].fillna("").astype(str).str.strip().str.upper()

    grouped = tx_hosp.groupby("GEOID", sort=False)
    agg = grouped.agg(
        hospital_count=("hospital_id", "size"),
        beds_reported_all_sum=("beds", "sum"),
        hospitals_with_beds_all_count=("beds", "count"),
    )
    opened = tx_hosp.loc[tx_hosp["status_norm"].eq("OPEN")].groupby("GEOID")
    open_beds = opened["beds"].agg([("beds_reported_open_sum", "sum"), ("hospitals_with_beds_open_count", "count")])
    agg = agg.join(open_beds, how="left")
    agg["hospitals_missing_beds_count"] = agg["hospital_count"] - agg["hospitals_with_beds_all_count"]

    def category_counts(field: str, categories: list[str], prefix: str) -> pd.DataFrame:
        tab = pd.crosstab(tx_hosp["GEOID"], tx_hosp[field])
        result = pd.DataFrame(index=tab.index)
        for category in categories:
            result[f"{prefix}_{category.lower().replace(' ', '_')}_count"] = tab[category] if category in tab else 0
        return result

    agg = agg.join(category_counts("status_norm", ["OPEN", "CLOSED"], ""))
    agg.rename(columns={"_open_count": "open_hospital_count", "_closed_count": "closed_hospital_count"}, inplace=True)
    status_known = tx_hosp["status_norm"].isin(["OPEN", "CLOSED"])
    status_other = tx_hosp.loc[~status_known].groupby("GEOID").size().rename("status_other_or_missing_count")
    agg = agg.join(status_other)

    agg = agg.join(category_counts("type_norm", TYPE_LEVELS, "hospital_type"))
    type_other = tx_hosp.loc[~tx_hosp["type_norm"].isin(TYPE_LEVELS)].groupby("GEOID").size().rename("hospital_type_other_or_missing_count")
    agg = agg.join(type_other)
    agg = agg.join(category_counts("trauma_norm", TRAUMA_LEVELS, "trauma"))
    trauma_other = tx_hosp.loc[~tx_hosp["trauma_norm"].isin(TRAUMA_LEVELS) & tx_hosp["trauma_norm"].ne("")].groupby("GEOID").size().rename("trauma_other_count")
    agg = agg.join(trauma_other)
    agg["trauma_unknown_count"] = grouped["trauma_norm"].apply(lambda s: s.eq("").sum())
    agg = agg.join(category_counts("helipad_norm", ["Y", "N"], "helipad"))
    agg.rename(columns={"helipad_y_count": "helipad_yes_count", "helipad_n_count": "helipad_no_count"}, inplace=True)
    helipad_other = tx_hosp.loc[~tx_hosp["helipad_norm"].isin(["Y", "N"]) & tx_hosp["helipad_norm"].ne("")].groupby("GEOID").size().rename("helipad_other_count")
    agg = agg.join(helipad_other)
    agg["helipad_unknown_count"] = grouped["helipad_norm"].apply(lambda s: s.eq("").sum())

    agg = agg.reset_index()
    result = population[["GEOID", "county_fips", "county_name", "population_2024"]].merge(
        agg, how="left", on="GEOID", validate="one_to_one"
    )

    # County-level facility counts are zero when no source facility record was
    # present. Bed sums are explicitly labeled reported sums; zero means no
    # nonmissing bed values were recorded, not verified zero capacity.
    count_cols = [c for c in result.columns if c.endswith("_count") or c == "hospital_count"]
    sum_cols = ["beds_reported_all_sum", "beds_reported_open_sum"]
    result[count_cols + sum_cols] = result[count_cols + sum_cols].fillna(0)
    result["county_fips"] = result["county_fips"].str.zfill(3)
    result["state_fips"] = "48"
    result["state"] = "Texas"

    county_layer = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("48")].copy()
    county_layer["GEOID"] = county_layer["GEOID"].astype(str).str.zfill(5)
    if county_layer.crs is None:
        # RFC 7946 GeoJSON coordinates are longitude/latitude (WGS 84).
        county_layer = county_layer.set_crs("EPSG:4326")
    if county_layer["GEOID"].duplicated().any() or len(county_layer) != 254:
        raise ValueError("County geometry input is not 254 unique Texas county GEOIDs")
    if set(county_layer["GEOID"]) != set(result["GEOID"]):
        raise ValueError("Texas county geometry and population GEOID sets differ")

    output = county_layer[["GEOID", "geometry"]].merge(result, on="GEOID", how="left", validate="one_to_one")
    if output["population_2024"].isna().any() or output.geometry.isna().any():
        raise ValueError("Output has missing population or county geometry")
    if not output.geometry.is_valid.all():
        raise ValueError("Invalid county geometry found; repair must be documented before export")

    # Stable ordering and explicit, consistent schema in both formats.
    result = result.sort_values("GEOID").reset_index(drop=True)
    output = output.sort_values("GEOID").reset_index(drop=True)
    columns = ["GEOID", "state_fips", "county_fips", "county_name", "state", "population_2024",
               "hospital_count", "open_hospital_count", "closed_hospital_count", "status_other_or_missing_count",
               "beds_reported_all_sum", "beds_reported_open_sum", "hospitals_with_beds_all_count",
               "hospitals_with_beds_open_count", "hospitals_missing_beds_count"]
    columns += [f"hospital_type_{t.lower().replace(' ', '_')}_count" for t in TYPE_LEVELS]
    columns += ["hospital_type_other_or_missing_count"]
    columns += [f"trauma_{t.lower().replace(' ', '_')}_count" for t in TRAUMA_LEVELS]
    columns += ["trauma_other_count", "trauma_unknown_count", "helipad_yes_count", "helipad_no_count",
                "helipad_other_count", "helipad_unknown_count"]
    result = result[columns]
    output = output[["GEOID", "geometry"] + [c for c in columns if c != "GEOID"]]

    csv_path = out_dir / "tx_county_services.csv"
    gpkg_path = out_dir / "tx_county_services.gpkg"
    result.to_csv(csv_path, index=False)
    output.to_file(gpkg_path, layer="tx_county_services", driver="GPKG", index=False)

    # Re-open and reconcile the deliverables to the source totals.
    check_csv = pd.read_csv(csv_path, dtype={"GEOID": str, "county_fips": str})
    check_geo = gpd.read_file(gpkg_path, layer="tx_county_services")
    assert len(check_csv) == len(check_geo) == 254
    assert check_csv["GEOID"].is_unique and check_geo["GEOID"].is_unique
    assert int(check_csv["hospital_count"].sum()) == len(tx_hosp)
    assert int(check_csv["open_hospital_count"].sum()) == int(tx_hosp["status_norm"].eq("OPEN").sum())
    assert int(check_csv["closed_hospital_count"].sum()) == int(tx_hosp["status_norm"].eq("CLOSED").sum())
    assert check_geo.crs is not None
    print(f"Wrote {csv_path} ({len(check_csv)} counties) and {gpkg_path} ({len(check_geo)} polygons)")
    print(f"Hospital records: {len(tx_hosp)}; open: {int(tx_hosp['status_norm'].eq('OPEN').sum())}; closed: {int(tx_hosp['status_norm'].eq('CLOSED').sum())}; recorded beds: {int(tx_hosp['beds'].sum())}")


if __name__ == "__main__":
    main()
'''
path=w/'build_services.py'; path.write_text(script); path.chmod(0o755)
print(path, path.stat().st_size)
