import os, textwrap
work=os.environ['AGENT_WORKSPACE']; script=r'''#!/usr/bin/env python3
"""Validate Texas tract/ACS join and write Harris County comparison deliverables."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TRACT_FILE = DATA / "tracts_tx.gpkg"
ACS_FILE = DATA / "acs_tx.csv"
COUNTY_FILE = DATA / "counties.geojson"

# Keep identifier fields textual: GEOIDs are fixed-width strings.
tracts = gpd.read_file(TRACT_FILE)
acs = pd.read_csv(ACS_FILE, dtype={"GEOID": "string", "state": "string", "county": "string", "tract": "string"})
counties = gpd.read_file(COUNTY_FILE)
for col in ["STATEFP", "COUNTYFP", "GEOID"]:
    tracts[col] = tracts[col].astype("string")
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs["state"] = acs["state"].str.zfill(2)
acs["county"] = acs["county"].str.zfill(3)

# Check code-derived identifiers before joining.
acs_code_geoid = acs["state"] + acs["county"] + acs["tract"].str.zfill(6)
code_mismatch = int((acs_code_geoid != acs["GEOID"]).sum())
if acs["GEOID"].duplicated().any() or tracts["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs prevent a one-to-one tract join")

# Statewide diagnostics establish whether unmatched geography is county-specific.
tx_geo = set(tracts.loc[tracts.STATEFP == "48", "GEOID"].dropna())
tx_acs = set(acs.loc[acs.state == "48", "GEOID"].dropna())
h_geo = set(tracts.loc[(tracts.STATEFP == "48") & (tracts.COUNTYFP == "201"), "GEOID"])
h_acs = set(acs.loc[(acs.state == "48") & (acs.county == "201"), "GEOID"])

county = counties.loc[counties["GEOID"].astype(str).str.zfill(5) == "48201"]
if len(county) != 1:
    raise ValueError(f"Expected exactly one Harris County boundary, found {len(county)}")

# FIPS selection is used rather than spatial clipping: tract geography is county-coded.
harris = tracts.loc[(tracts.STATEFP == "48") & (tracts.COUNTYFP == "201")].copy()
acs_harris = acs.loc[(acs.state == "48") & (acs.county == "201")].copy()
# Use a left join so any unmatched tract remains visible in the deliverable.
joined = harris.merge(acs_harris, on="GEOID", how="left", indicator=True, validate="one_to_one")
joined["geo_match"] = joined["_merge"].eq("both")
joined = joined.drop(columns="_merge")

numcols = ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
for col in numcols:
    joined[col] = pd.to_numeric(joined[col], errors="coerce")
# A usable comparison record needs both measures, a positive poverty universe,
# and logically consistent counts; income is not imputed.
joined["income_available"] = joined["median_household_income_usd_est"].notna()
joined["poverty_available"] = joined["poverty_universe_est"].notna() & joined["below_poverty_est"].notna() & (joined["poverty_universe_est"] > 0)
joined["poverty_counts_valid"] = (
    joined["poverty_universe_est"].notna() & joined["below_poverty_est"].notna()
    & (joined["poverty_universe_est"] >= 0) & (joined["below_poverty_est"] >= 0)
    & (joined["below_poverty_est"] <= joined["poverty_universe_est"])
)
joined["usable"] = joined["geo_match"] & joined["income_available"] & joined["poverty_available"] & joined["poverty_counts_valid"]
joined["exclusion_reason"] = ""
joined.loc[~joined.geo_match, "exclusion_reason"] = "no_matching_ACS_GEOID"
joined.loc[joined.geo_match & ~joined.income_available, "exclusion_reason"] = "income_estimate_unavailable"
joined.loc[joined.geo_match & joined.income_available & ~joined.poverty_available, "exclusion_reason"] = "poverty_universe_unavailable_or_zero"
joined.loc[joined.geo_match & joined.income_available & joined.poverty_available & ~joined.poverty_counts_valid, "exclusion_reason"] = "invalid_poverty_counts"
joined["poverty_rate_pct_est"] = np.where(
    joined["poverty_available"] & joined["poverty_counts_valid"],
    joined["below_poverty_est"] / joined["poverty_universe_est"] * 100.0,
    np.nan,
)

if not joined.geometry.is_valid.all():
    raise ValueError("Invalid Harris tract geometry found")
# Output all Harris tracts, including unavailable records, to make exclusions auditable.
joined = joined.rename(columns={"NAME_x": "tract_name", "NAME_y": "acs_name"})
# merge normally retains tract NAME and ACS NAME suffixes; use explicit safe names.
if "NAME" in joined.columns:
    joined = joined.rename(columns={"NAME": "tract_name"})
joined.to_file(OUT / "validated_tracts.gpkg", layer="validated_tracts", driver="GPKG", index=False)

# Summaries use ALAND (Census tract land area in square metres) and ACS total-population
# estimates. Coverage denominators are all Harris tracts / their summed tract estimates.
all_pop = float(joined["total_population_est"].sum(min_count=1))
all_land = float(joined["ALAND"].sum())
usable = joined["usable"]
usable_pop = float(joined.loc[usable, "total_population_est"].sum(min_count=1))
usable_land = float(joined.loc[usable, "ALAND"].sum())
metrics = []
def add(metric, value, unit, denominator="", pct="", notes=""):
    metrics.append({"metric": metric, "value": value, "unit": unit, "denominator": denominator, "percent_of_denominator": pct, "notes": notes})
def pct(n, d):
    return (100.0 * n / d) if d else np.nan

add("Texas tract geometries", len(tx_geo), "tracts", notes="Unique 11-digit GEOIDs in Texas tract layer")
add("Texas ACS records", len(tx_acs), "records", notes="Unique Texas ACS GEOIDs")
add("Texas tract GEOIDs without ACS", len(tx_geo - tx_acs), "tracts", len(tx_geo), pct(len(tx_geo-tx_acs),len(tx_geo)), "Unmatched tract geometries")
add("Texas ACS GEOIDs without tract geometry", len(tx_acs - tx_geo), "records", len(tx_acs), pct(len(tx_acs-tx_geo),len(tx_acs)), "Unmatched ACS records")
add("Harris county boundary features", len(county), "features", notes="County boundary GEOID 48201")
add("Harris tract geometries", len(h_geo), "tracts")
add("Harris ACS records", len(h_acs), "records")
add("Harris tract GEOIDs without ACS", len(h_geo - h_acs), "tracts", len(h_geo), pct(len(h_geo-h_acs),len(h_geo)), "Unmatched Harris tract geometries")
add("Harris ACS GEOIDs without tract geometry", len(h_acs - h_geo), "records", len(h_acs), pct(len(h_acs-h_geo),len(h_acs)), "ACS records without Harris tract geometry")
add("ACS GEOID vs state+county+tract code mismatches", code_mismatch, "records", len(acs), pct(code_mismatch,len(acs)), "Texas ACS source-wide concatenation check")
add("Harris matched tracts", int(joined.geo_match.sum()), "tracts", len(joined), pct(int(joined.geo_match.sum()),len(joined)), "One-to-one GEOID join")
add("Harris income estimates unavailable", int((~joined.income_available).sum()), "tracts", len(joined), pct(int((~joined.income_available).sum()),len(joined)), "No income imputation")
add("Harris zero poverty-universe estimates", int((joined.poverty_universe_est == 0).sum()), "tracts", len(joined), pct(int((joined.poverty_universe_est == 0).sum()),len(joined)), "Cannot calculate a poverty rate for zero denominator")
add("Harris poverty count inconsistencies", int((~joined.poverty_counts_valid & joined.poverty_universe_est.notna() & joined.below_poverty_est.notna()).sum()), "tracts", notes="Below-poverty must be between zero and poverty universe")
add("Harris total population estimate", all_pop, "persons", notes="Sum over all matched Harris tract records")
add("Usable tracts", int(usable.sum()), "tracts", len(joined), pct(int(usable.sum()),len(joined)), "Both income and computable, internally consistent poverty rate")
add("Usable-record population", usable_pop, "persons", all_pop, pct(usable_pop, all_pop), "Sum of total_population_est on usable tracts")
add("All Harris tract land area", all_land, "m2", notes="Sum of Census ALAND")
add("Usable-record land area", usable_land, "m2", all_land, pct(usable_land,all_land), "Sum of Census ALAND on usable tracts")
add("Usable-record land area", usable_land/1e6, "km2", notes="ALAND conversion; not polygon area recomputed from longitude/latitude")
add("Usable-record land area", usable_land/2589988.110336, "square miles", notes="ALAND conversion")
add("ACS estimate columns with missing values in Harris", int(joined[numcols].isna().any(axis=1).sum()), "tracts", len(joined), notes="At least one of four requested source estimate fields is null")

pd.DataFrame(metrics).to_csv(OUT / "coverage_audit.csv", index=False)
print(f"Wrote {OUT/'validated_tracts.gpkg'}, {OUT/'coverage_audit.csv'}; Harris {len(joined)} tracts, usable {int(usable.sum())}")
'''
open(work+'/analysis.py','w').write(script)
print('wrote',len(script))