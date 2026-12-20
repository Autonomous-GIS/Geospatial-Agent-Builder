import os,textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build and audit Pinal County, AZ tract-to-ACS table from local inputs.

IDs remain strings. Joins require explicit state/county/tract agreement; GEOID
is independently checked, and suspect Pinal candidates are retained as audit rows.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

# Keep geographic codes textual to preserve leading zeroes.
acs = pd.read_csv(DATA / "acs_az.csv", dtype="string", keep_default_na=True)
tracts = gpd.read_file(DATA / "tracts_az.gpkg")
for col in ["STATEFP", "COUNTYFP", "TRACTCE", "GEOID"]:
    tracts[col] = tracts[col].astype("string")
for col in ["state", "county", "tract", "GEOID"]:
    acs[col] = acs[col].astype("string")

# Broad candidate rule prevents a conflicting supplied identifier from hiding
# an apparent Pinal record: any of component county, GEOID prefix, or NAME.
pinal_name = acs["NAME"].str.contains("Pinal County", case=False, na=False)
pinal_geoid = acs["GEOID"].str.startswith("04021", na=False)
pinal_county = (acs["state"].eq("04") & acs["county"].eq("021"))
cand_mask = pinal_name | pinal_geoid | pinal_county
cand = acs.loc[cand_mask].copy()

acs_expected = cand["state"].fillna("") + cand["county"].fillna("") + cand["tract"].fillna("")
cand["acs_component_geoid"] = acs_expected
cand["acs_geoid_agrees_with_components"] = cand["GEOID"].eq(acs_expected)
# Canonical Pinal table rows must have all components and independently
# consistent GEOID. No fuzzy/name-based reassignment is performed.
valid_mask = (cand["state"].eq("04") & cand["county"].eq("021") &
              cand["tract"].notna() & cand["GEOID"].notna() &
              cand["acs_geoid_agrees_with_components"])
valid = cand.loc[valid_mask].copy()

geo = tracts.loc[(tracts["STATEFP"].eq("04")) & (tracts["COUNTYFP"].eq("021"))].copy()
geo["geo_component_geoid"] = geo["STATEFP"] + geo["COUNTYFP"] + geo["TRACTCE"]
geo["geo_geoid_agrees_with_components"] = geo["GEOID"].eq(geo["geo_component_geoid"])
if not geo["geo_geoid_agrees_with_components"].all():
    raise ValueError("Pinal geography GEOID disagrees with its state/county/tract components")
if geo.duplicated(["STATEFP", "COUNTYFP", "TRACTCE"]).any():
    raise ValueError("Pinal geography compound keys are not unique")
if valid.duplicated(["state", "county", "tract"]).any():
    raise ValueError("Consistent Pinal ACS compound keys are not unique")

# A one-to-one join on the full compound key, not display name or GEOID alone.
acs_cols = ["NAME", "total_population_est", "median_household_income_usd_est",
            "poverty_universe_est", "below_poverty_est", "state", "county", "tract",
            "GEOID", "acs_component_geoid", "acs_geoid_agrees_with_components"]
joined = geo.merge(
    valid[acs_cols], how="left",
    left_on=["STATEFP", "COUNTYFP", "TRACTCE"],
    right_on=["state", "county", "tract"],
    validate="one_to_one", indicator=True,
)
joined["match_status"] = joined["_merge"].map({"both": "matched", "left_only": "tract_without_acs"}).astype("string")
joined["identifier_agreement"] = joined["_merge"].map({"both": "all_supplied_ids_agree", "left_only": "no_acs_compound_key_match"}).astype("string")
matched_ids = set(valid.loc[valid.set_index(["state", "county", "tract"]).index.isin(
    set(map(tuple, joined.loc[joined["_merge"].eq("both"), ["STATEFP", "COUNTYFP", "TRACTCE"]].itertuples(index=False, name=None)))), "GEOID"])
# Preserve every apparent Pinal ACS candidate that cannot be safely matched,
# including inconsistent identifiers, rather than silently dropping it.
matched_tuples = set(map(tuple, joined.loc[joined["_merge"].eq("both"), ["state", "county", "tract"]].itertuples(index=False, name=None)))
unmatched = cand.loc[~cand.apply(lambda r: (r["state"], r["county"], r["tract"]) in matched_tuples and bool(r["acs_geoid_agrees_with_components"]), axis=1)].copy()
if len(unmatched):
    extra = pd.DataFrame({
        "STATEFP": pd.Series(pd.NA, index=unmatched.index, dtype="string"),
        "COUNTYFP": pd.Series(pd.NA, index=unmatched.index, dtype="string"),
        "TRACTCE": pd.Series(pd.NA, index=unmatched.index, dtype="string"),
        "GEOID_geo": pd.Series(pd.NA, index=unmatched.index, dtype="string"),
        "geo_component_geoid": pd.Series(pd.NA, index=unmatched.index, dtype="string"),
        "geo_geoid_agrees_with_components": pd.Series(pd.NA, index=unmatched.index, dtype="boolean"),
        "NAME": unmatched["NAME"], "total_population_est": unmatched["total_population_est"],
        "median_household_income_usd_est": unmatched["median_household_income_usd_est"],
        "poverty_universe_est": unmatched["poverty_universe_est"], "below_poverty_est": unmatched["below_poverty_est"],
        "state": unmatched["state"], "county": unmatched["county"], "tract": unmatched["tract"],
        "GEOID": unmatched["GEOID"], "acs_component_geoid": unmatched["acs_component_geoid"],
        "acs_geoid_agrees_with_components": unmatched["acs_geoid_agrees_with_components"],
        "_merge": "right_only",
    }, index=unmatched.index)
    # Harmonize geometry output's GEOID column before concatenation.
    joined = joined.rename(columns={"GEOID": "GEOID_geo"})
    extra["match_status"] = unmatched.apply(
        lambda r: "identifier_conflict" if not bool(r["acs_geoid_agrees_with_components"]) or not (r["state"] == "04" and r["county"] == "021") else "acs_without_tract_geometry", axis=1).values
    extra["identifier_agreement"] = unmatched.apply(
        lambda r: "conflicting_supplied_ids" if not bool(r["acs_geoid_agrees_with_components"]) or not (r["state"] == "04" and r["county"] == "021") else "consistent_ids_but_no_geometry_match", axis=1).values
    joined = pd.concat([joined, extra], ignore_index=True, sort=False)
else:
    joined = joined.rename(columns={"GEOID": "GEOID_geo"})

# Normalize output field names and make identifier sources explicit.
joined = joined.rename(columns={
    "STATEFP": "geo_state", "COUNTYFP": "geo_county", "TRACTCE": "geo_tract",
    "GEOID_geo": "geo_GEOID", "geo_component_geoid": "geo_component_GEOID",
    "state": "acs_state", "county": "acs_county", "tract": "acs_tract", "GEOID": "acs_GEOID",
    "NAME": "acs_NAME",
})
joined = joined.drop(columns=[c for c in ["_merge", "geometry"] if c in joined.columns])
# Sort geography rows first, then any orphan audit rows deterministically.
joined["_sort_key"] = joined["geo_GEOID"].fillna(joined["acs_GEOID"])
joined = joined.sort_values("_sort_key", kind="stable").drop(columns="_sort_key")
joined.to_csv(OUT / "results.csv", index=False)

# Global identifier and coverage audit (ACS and supplied tract reference).
acs_all_component = acs["state"].fillna("") + acs["county"].fillna("") + acs["tract"].fillna("")
acs_global_agree = acs["GEOID"].eq(acs_all_component)
geo_all_component = tracts["STATEFP"] + tracts["COUNTYFP"] + tracts["TRACTCE"]
geo_global_agree = tracts["GEOID"].eq(geo_all_component)
acs_geo_ids = set(acs["GEOID"].dropna())
geo_ids = set(tracts["GEOID"].dropna())
print({
    "acs_rows": len(acs), "tract_rows": len(tracts),
    "acs_component_disagreements": int((~acs_global_agree).sum()),
    "geography_component_disagreements": int((~geo_global_agree).sum()),
    "acs_duplicate_GEOIDs": int(acs["GEOID"].duplicated().sum()),
    "geography_duplicate_GEOIDs": int(tracts["GEOID"].duplicated().sum()),
    "ACS_GEOIDs_without_geometry": len(acs_geo_ids - geo_ids),
    "geometry_GEOIDs_without_ACS": len(geo_ids - acs_geo_ids),
    "pinal_geography_rows": len(geo), "pinal_acs_candidates": len(cand),
    "pinal_consistent_acs_rows": len(valid), "pinal_output_rows": len(joined),
    "pinal_matched_rows": int((joined["match_status"] == "matched").sum()),
    "pinal_unmatched_or_conflicting_rows": int((joined["match_status"] != "matched").sum()),
})
'''
# remove unnecessary matched_ids complex block? keep but check syntax. write
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))