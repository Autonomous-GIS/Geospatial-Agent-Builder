#!/usr/bin/env python3
"""Florida county recorded-bed-rate sensitivity analysis.

Reads the supplied, read-only CSV inputs from AGENT_DATA_DIR and writes
results.csv to AGENT_WORKSPACE. The median-fill columns are arithmetic stress
tests only; they are not estimates of true capacity.
"""
import os
import json
from pathlib import Path
import numpy as np
import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

h = pd.read_csv(DATA / "hospitals.csv")
pop = pd.read_csv(DATA / "county_population.csv")
# Population input contains several states; use state-specific full GEOID keys.
pop = pop.loc[pop["state_fips"].eq(12)].copy()
h = h.loc[h["state"].eq("FL")].copy()

assert len(pop) == 67 and pop["GEOID"].is_unique and pop["population_2024"].gt(0).all()
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    geo = json.load(f)
fl_features = [feat for feat in geo["features"] if str(feat["properties"]["GEOID"]).startswith("12")]
geoids = {int(feat["properties"]["GEOID"]) for feat in fl_features}
assert geoids == set(pop["GEOID"]), "Florida population table and county geometry do not align"
county_geoms = {int(feat["properties"]["GEOID"]): shape(feat["geometry"]) for feat in fl_features}
h["coordinate_county_mismatch"] = [not county_geoms[int(row.county_fips)].covers(Point(row.longitude, row.latitude)) for row in h.itertuples()]
assert h["hospital_id"].is_unique, "Repeated facility IDs require resolution before aggregation"
assert h["county_fips"].isin(pop["GEOID"]).all(), "Unmatched Florida facility county GEOID"
assert h["status"].isin(["OPEN", "CLOSED"]).all()
assert h["beds"].dropna().ge(0).all() and h["beds"].dropna().mod(1).eq(0).all()

out = pop[["GEOID", "county_name", "population_2024"]].rename(
    columns={"GEOID": "county_fips", "county_name": "county_name"}
).copy()
coord_audit = h.groupby("county_fips")["coordinate_county_mismatch"].sum().astype(int)
out["coordinate_county_mismatch_records"] = out["county_fips"].map(coord_audit).fillna(0).astype(int)

for scenario, eligible in (("all", h), ("open", h.loc[h["status"].eq("OPEN")])):
    beds = eligible["beds"]
    median = float(beds.median()) if beds.notna().any() else np.nan
    grp = eligible.assign(
        bed_positive=eligible["beds"].gt(0).fillna(False).astype(int),
        bed_zero=eligible["beds"].eq(0).fillna(False).astype(int),
        bed_unknown=eligible["beds"].isna().astype(int),
        bed_known=eligible["beds"].notna().astype(int),
        known_beds=eligible["beds"].fillna(0),
        medianfill_beds=eligible["beds"].fillna(median),
        is_open=eligible["status"].eq("OPEN").astype(int),
        is_closed=eligible["status"].eq("CLOSED").astype(int),
    ).groupby("county_fips", as_index=True).agg(
        facility_records=("hospital_id", "size"),
        open_records=("is_open", "sum"), closed_records=("is_closed", "sum"),
        known_capacity_records=("bed_known", "sum"),
        unknown_capacity_records=("bed_unknown", "sum"),
        known_zero_records=("bed_zero", "sum"),
        positive_capacity_records=("bed_positive", "sum"),
        recorded_known_beds=("known_beds", "sum"),
        median_stress_beds=("medianfill_beds", "sum"),
    ).rename(columns=lambda c: f"{scenario}_{c}")
    out = out.join(grp, on="county_fips")
    # Counties with no listed facilities have zero listed records/beds, not proof
    # that no care exists in the county.
    countcols = [c for c in out.columns if c.startswith(f"{scenario}_") and c.endswith(("records", "beds"))]
    out[countcols] = out[countcols].fillna(0)
    for x in ["facility_records", "open_records", "closed_records", "known_capacity_records",
              "unknown_capacity_records", "known_zero_records", "positive_capacity_records"]:
        c = f"{scenario}_{x}"
        out[c] = out[c].astype(int)
    # The primary measure omits unknown beds; the zero-assumption version is
    # numerically identical but semantically distinct.
    out[f"{scenario}_recorded_known_beds_per_1000"] = out[f"{scenario}_recorded_known_beds"] / out["population_2024"] * 1000
    out[f"{scenario}_unknown_as_zero_beds_per_1000"] = out[f"{scenario}_recorded_known_beds_per_1000"]
    out[f"{scenario}_median_fill_beds_per_1000"] = out[f"{scenario}_median_stress_beds"] / out["population_2024"] * 1000
    out[f"{scenario}_known_record_coverage_pct"] = np.where(
        out[f"{scenario}_facility_records"].gt(0),
        100 * out[f"{scenario}_known_capacity_records"] / out[f"{scenario}_facility_records"], np.nan)
    for measure in ("recorded_known_beds_per_1000", "median_fill_beds_per_1000"):
        out[f"{scenario}_{measure}_rank"] = out[f"{scenario}_{measure}"].rank(method="min", ascending=False).astype(int)

# The open-only view has no CLOSED records by construction; avoid redundant columns.
out = out.drop(columns=["open_open_records", "open_closed_records"])

# Explicit differences and rank sensitivity.
out["open_minus_all_known_beds"] = out["open_recorded_known_beds"] - out["all_recorded_known_beds"]
out["open_minus_all_known_rate_per_1000"] = out["open_recorded_known_beds_per_1000"] - out["all_recorded_known_beds_per_1000"]
out["open_minus_all_rank_change"] = out["open_recorded_known_beds_per_1000_rank"] - out["all_recorded_known_beds_per_1000_rank"]
out["all_median_fill_rank_change"] = out["all_median_fill_beds_per_1000_rank"] - out["all_recorded_known_beds_per_1000_rank"]
out["open_median_fill_rank_change"] = out["open_median_fill_beds_per_1000_rank"] - out["open_recorded_known_beds_per_1000_rank"]

# Reconciliation and output checks.
assert len(out) == 67 and out["county_fips"].is_unique
assert out["population_2024"].sum() == int(pop["population_2024"].sum())
assert int(out["all_facility_records"].sum()) == len(h)
assert int(out["open_facility_records"].sum()) == int(h["status"].eq("OPEN").sum())
assert int(out["all_recorded_known_beds"].sum()) == int(h["beds"].sum())
assert int(out["open_recorded_known_beds"].sum()) == int(h.loc[h.status.eq("OPEN"), "beds"].sum())
assert (out["all_unknown_capacity_records"] == out["all_facility_records"] - out["all_known_capacity_records"]).all()
assert np.isfinite(out[["all_recorded_known_beds_per_1000", "open_recorded_known_beds_per_1000"]]).all().all()

out = out.sort_values("county_fips")
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

# Print compact audit metrics for note preparation.
def rank_stats(a, b):
    ra, rb = out[a], out[b]
    rho = ra.corr(rb, method="spearman")
    return {"spearman": float(rho), "median_abs_rank_change": float((ra-rb).abs().median()),
            "max_abs_rank_change": int((ra-rb).abs().max()), "count_changed": int((ra!=rb).sum()),
            "top5_overlap": int(len(set(out.nsmallest(5,a).county_fips)&set(out.nsmallest(5,b).county_fips)))}

print("Florida facilities", len(h), "known beds", int(h.beds.sum()), "unknown", int(h.beds.isna().sum()),
      "OPEN facilities", int(h.status.eq("OPEN").sum()), "CLOSED beds", int(h.loc[h.status.eq("CLOSED"),"beds"].sum()))
print("county population", int(out.population_2024.sum()), "facilities represented in counties", int(out.all_facility_records.gt(0).sum()))
print("coordinate/FIPS county conflicts", int(h.coordinate_county_mismatch.sum()), h.loc[h.coordinate_county_mismatch, ["hospital_id", "county", "county_fips", "beds", "type"]].to_dict("records"))
print("all known rate statewide per 1000", float(out.all_recorded_known_beds.sum()/out.population_2024.sum()*1000))
print("open known rate statewide per 1000", float(out.open_recorded_known_beds.sum()/out.population_2024.sum()*1000))
print("all vs open ranks", rank_stats("all_recorded_known_beds_per_1000_rank", "open_recorded_known_beds_per_1000_rank"))
print("all known vs median fill ranks", rank_stats("all_recorded_known_beds_per_1000_rank", "all_median_fill_beds_per_1000_rank"))
print("open known vs median fill ranks", rank_stats("open_recorded_known_beds_per_1000_rank", "open_median_fill_beds_per_1000_rank"))
print("all status records by status", h.status.value_counts().to_dict())
print("unknown county counts", h.loc[h.beds.isna()].groupby("county").size().to_dict())
print("Top counties all known", out.nlargest(5,"all_recorded_known_beds_per_1000")[['county_name','all_recorded_known_beds_per_1000']].to_dict('records'))
print("Top counties open known", out.nlargest(5,"open_recorded_known_beds_per_1000")[['county_name','open_recorded_known_beds_per_1000']].to_dict('records'))
print("Largest county rank changes status", out.assign(abschange=out.open_minus_all_rank_change.abs()).nlargest(5,'abschange')[['county_name','open_minus_all_rank_change','open_minus_all_known_beds']].to_dict('records'))
print("Largest county rank changes median all", out.assign(abschange=out.all_median_fill_rank_change.abs()).nlargest(5,'abschange')[['county_name','all_median_fill_rank_change','all_unknown_capacity_records']].to_dict('records'))
