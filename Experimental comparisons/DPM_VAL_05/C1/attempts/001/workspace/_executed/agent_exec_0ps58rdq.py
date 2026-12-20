from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Validate Harris County tract/ACS coverage and write audit deliverables.

Inputs are read-only and located in AGENT_DATA_DIR. Outputs are written to
AGENT_WORKSPACE. GEOID is the stable string join key. Usable-for-comparison
requires a nonmissing median household income estimate and a valid poverty
numerator/positive poverty universe (so a tract poverty rate can be computed).
"""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_GEOID = "48201"  # Harris County, Texas (state 48, county 201)

# County boundary selects/validates the requested geography; tract membership
# and ACS linkage are determined by Census GEOID, not a spatial clip.
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    counties = json.load(f)
features = [x for x in counties["features"] if str(x["properties"].get("GEOID", "")).zfill(5) == COUNTY_GEOID]
if len(features) != 1:
    raise ValueError(f"Expected one county boundary for {COUNTY_GEOID}; found {len(features)}")
county_props = features[0]["properties"]

tracts_all = gpd.read_file(DATA / "tracts_tx.gpkg")
for col in ("GEOID", "STATEFP", "COUNTYFP", "TRACTCE"):
    if col not in tracts_all:
        raise ValueError(f"Tract input lacks {col}")
tracts_all["GEOID"] = tracts_all["GEOID"].astype("string").str.zfill(11)
tracts = tracts_all.loc[tracts_all["GEOID"].str.startswith(COUNTY_GEOID)].copy()
if not ((tracts["STATEFP"].astype(str).str.zfill(2) == "48") &
        (tracts["COUNTYFP"].astype(str).str.zfill(3) == "201")).all():
    raise ValueError("GEOID and tract state/county component disagree")
if tracts["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs in geometry layer")

acs = pd.read_csv(DATA / "acs_tx.csv", dtype={"GEOID": "string", "state": "string", "county": "string", "tract": "string"})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs_harris = acs.loc[acs["GEOID"].str.startswith(COUNTY_GEOID)].copy()
if acs_harris["GEOID"].duplicated().any():
    raise ValueError("Duplicate Harris County ACS GEOIDs")
# Validate component keys too, where provided.
if not ((acs_harris["state"].str.zfill(2) == "48") &
        (acs_harris["county"].str.zfill(3) == "201")).all():
    raise ValueError("ACS GEOID and state/county columns disagree")

value_cols = ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
for col in value_cols:
    acs_harris[col] = pd.to_numeric(acs_harris[col], errors="coerce")
# Preserve every geometry record, including unmatched tracts.
joined = tracts.merge(acs_harris, on="GEOID", how="left", validate="one_to_one", indicator=True, suffixes=("_geo", "_acs"))
# ACS-only records remain observable in the audit instead of disappearing in a left join.
geom_keys = set(tracts["GEOID"])
acs_only = acs_harris.loc[~acs_harris["GEOID"].isin(geom_keys)]
joined["acs_matched"] = joined["_merge"].eq("both")
joined["income_available"] = joined["median_household_income_usd_est"].notna()
# Zero/missing/negative poverty universe cannot support a rate. Counts must be
# nonnegative and below-poverty cannot exceed the universe.
joined["poverty_available"] = (
    joined["poverty_universe_est"].gt(0) &
    joined["below_poverty_est"].ge(0) &
    joined["below_poverty_est"].le(joined["poverty_universe_est"])
)
joined["usable_both"] = joined["acs_matched"] & joined["income_available"] & joined["poverty_available"]
joined["poverty_rate_pct"] = np.where(
    joined["poverty_available"],
    100.0 * joined["below_poverty_est"] / joined["poverty_universe_est"], np.nan)
joined["land_area_m2"] = pd.to_numeric(joined["ALAND"], errors="coerce")
joined["exclusion_reason"] = "usable"
joined.loc[~joined["acs_matched"], "exclusion_reason"] = "no_matching_ACS_GEOID"
joined.loc[joined["acs_matched"] & ~joined["income_available"] & joined["poverty_available"], "exclusion_reason"] = "income_estimate_missing"
joined.loc[joined["acs_matched"] & joined["income_available"] & ~joined["poverty_available"], "exclusion_reason"] = "poverty_estimate_unavailable_or_invalid"
joined.loc[joined["acs_matched"] & ~joined["income_available"] & ~joined["poverty_available"], "exclusion_reason"] = "income_and_poverty_unavailable"

# Hard validation gates: numeric population and land area are required for coverage.
if joined["total_population_est"].isna().any():
    raise ValueError("Missing tract population estimate prevents population coverage calculation")
if joined["land_area_m2"].isna().any() or joined["land_area_m2"].lt(0).any():
    raise ValueError("Missing/negative ALAND prevents land-area coverage calculation")
if joined.geometry.is_empty.any() or (~joined.geometry.is_valid).any():
    raise ValueError("Empty or invalid Harris tract geometry")
if (joined["total_population_est"] < 0).any():
    raise ValueError("Negative total population estimate")

universe_n = len(joined)
universe_pop = float(joined["total_population_est"].sum())
universe_land = float(joined["land_area_m2"].sum())
if not universe_n or universe_pop <= 0 or universe_land <= 0:
    raise ValueError("Empty or zero-denominator county tract universe")

def agg_row(label, mask, note=""):
    d = joined.loc[mask]
    pop = float(d["total_population_est"].sum())
    land = float(d["land_area_m2"].sum())
    n = len(d)
    return {"category": label, "tract_count": n, "population_est": pop, "land_area_m2": land,
            "tract_share_pct": 100*n/universe_n, "population_share_pct": 100*pop/universe_pop,
            "land_area_share_pct": 100*land/universe_land, "note": note}

rows = [
    agg_row("TRACT_GEOGRAPHY_UNIVERSE", joined.index == joined.index,
            "All Harris GEOIDs in tract geometry input; population and ALAND denominators for shares."),
    agg_row("MATCHED_ACS_GEOGRAPHY", joined["acs_matched"], "One-to-one GEOID match; includes records with unavailable estimates."),
    agg_row("UNMATCHED_GEOMETRY", ~joined["acs_matched"], "Geometry tracts without a Harris ACS GEOID match."),
    agg_row("USABLE_FOR_BOTH_COMPARISONS", joined["usable_both"], "Income nonmissing and valid poverty numerator with positive universe."),
    agg_row("EXCLUDED_INCOME_MISSING_ONLY", joined["acs_matched"] & ~joined["income_available"] & joined["poverty_available"], "Poverty valid; income estimate unavailable."),
    agg_row("EXCLUDED_POVERTY_UNAVAILABLE_ONLY", joined["acs_matched"] & joined["income_available"] & ~joined["poverty_available"], "Income available; poverty estimate cannot support a rate."),
    agg_row("EXCLUDED_BOTH_ESTIMATES", joined["acs_matched"] & ~joined["income_available"] & ~joined["poverty_available"], "Both comparison requirements unavailable."),
    agg_row("INCOME_ESTIMATE_AVAILABLE", joined["acs_matched"] & joined["income_available"], "Overlapping availability indicator; not a mutually exclusive category."),
    agg_row("POVERTY_ESTIMATE_AVAILABLE", joined["acs_matched"] & joined["poverty_available"], "Overlapping availability indicator; positive universe and valid count."),
]
rows.append({"category":"ACS_RECORDS_WITHOUT_TRACT_GEOMETRY", "tract_count":len(acs_only),
             "population_est":np.nan, "land_area_m2":np.nan, "tract_share_pct":np.nan,
             "population_share_pct":np.nan, "land_area_share_pct":np.nan,
             "note":"Harris ACS GEOIDs absent from tract layer; no geometry-based population/area assigned."})
coverage = pd.DataFrame(rows)
coverage.to_csv(OUT / "coverage_audit.csv", index=False, float_format="%.6f")

# Include source geometry attributes plus explicit flags and derived rate. Remove
# merge-only implementation fields; preserve GEOID and all estimates for review.
out_cols = [c for c in tracts.columns if c != "geometry"] + value_cols + [
    "acs_matched", "income_available", "poverty_available", "usable_both",
    "poverty_rate_pct", "land_area_m2", "exclusion_reason"]
# Avoid duplicated columns should source schema evolve.
out_cols = list(dict.fromkeys(out_cols))
out_gdf = joined[out_cols + ["geometry"]].copy()
for col in ("acs_matched", "income_available", "poverty_available", "usable_both"):
    out_gdf[col] = out_gdf[col].astype("int8")
out_gdf.to_file(OUT / "validated_tracts.gpkg", layer="validated_tracts", driver="GPKG", index=False)

# Compact machine-readable task record for provenance and outstanding limitations.
state = {
    "objective": "Validate Harris County, TX tract geometry-to-ACS coverage for tract comparisons of estimated poverty and median household income.",
    "definitions": {"county_geoid":"48201", "join_key":"11-character Census GEOID string", "usable":"matched tract with nonmissing median household income estimate and valid below-poverty count over positive poverty universe", "population_coverage":"sum of total_population_est over usable tracts divided by all county tract total_population_est", "land_coverage":"sum of tract ALAND over usable tracts divided by all county tract ALAND"},
    "selected_method": "One-to-one left join on GEOID, preserve unmatched geometries, classify independent estimate availability and jointly usable records; use tract ALAND for land coverage.",
    "inputs": [{"path":str(DATA/x), "date_or_vintage":"not stated in supplied files", "units":"ACS estimates in USD/persons; ALAND in square metres", "provenance":"user-supplied local inputs"} for x in ["counties.geojson","acs_tx.csv","tracts_tx.gpkg"]],
    "verified_evidence": {"county_boundary_properties":county_props, "county_tract_geometries":universe_n, "matched_geometries":int(joined.acs_matched.sum()), "acs_without_geometry":int(len(acs_only)), "usable":int(joined.usable_both.sum()), "usable_population":float(joined.loc[joined.usable_both,"total_population_est"].sum()), "all_population":universe_pop, "usable_land_m2":float(joined.loc[joined.usable_both,"land_area_m2"].sum()), "all_land_m2":universe_land},
    "artifacts": [str(OUT/x) for x in ["validated_tracts.gpkg","coverage_audit.csv","decision_note.md","analysis.py"]],
    "completed_operations": ["County GEOID selection", "one-to-one GEOID join", "missingness and poverty-rate validity checks", "tract/population/land coverage calculation", "geometry validity checks", "GeoPackage and CSV export"],
    "unresolved_assumptions": ["ACS period/vintage, margin of error, and variable definitions are not documented in supplied inputs.", "No user-specified sufficiency threshold; coverage judgment is conditional and does not validate estimates' sampling uncertainty."],
    "validation_gates": {"one_to_one_join":bool(not joined.GEOID.duplicated().any() and joined.acs_matched.sum()+len(acs_only)==len(acs_harris)), "all_geometry_valid":bool(joined.geometry.is_valid.all()), "all_population_present":bool(joined.total_population_est.notna().all()), "all_land_present":bool(joined.land_area_m2.notna().all()), "outputs_written":True},
    "next_action": "Review decision_note.md; obtain ACS vintage/MOEs and investigate excluded-tract geography before asserting countywide estimates."
}
with open(OUT / "skill_task_state.json", "w", encoding="utf-8") as f:
    json.dump(state, f, indent=2)
print(json.dumps({"tracts":universe_n,"matched":int(joined.acs_matched.sum()),"acs_only":len(acs_only),"usable":int(joined.usable_both.sum()),"population":universe_pop,"usable_population":float(joined.loc[joined.usable_both,"total_population_est"].sum()),"land_m2":universe_land,"usable_land_m2":float(joined.loc[joined.usable_both,"land_area_m2"].sum()),"output":str(OUT)},indent=2))
'''
(w/'analysis.py').write_text(script)
print('written',w/'analysis.py')