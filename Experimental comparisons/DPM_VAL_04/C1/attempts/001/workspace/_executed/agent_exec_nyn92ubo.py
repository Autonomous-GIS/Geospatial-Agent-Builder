import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Audit tract eligibility for a median-household-income comparison.

Inputs are read-only: tracts_az.gpkg (layer tracts; Census ALAND in m2) and
acs_az.csv. Outputs results.csv to AGENT_WORKSPACE. Eligibility is based only
on availability of the income estimate; no imputation or source edits occur.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
COUNTY_GEOID_PREFIX = "04021"  # Arizona (04), Pinal County (021)

tracts = gpd.read_file(DATA / "tracts_az.gpkg", layer="tracts")
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"GEOID": "string"})

# Select Pinal tracts from boundary identifiers; select matching ACS rows by GEOID.
tracts = tracts.loc[(tracts["STATEFP"] == "04") & (tracts["COUNTYFP"] == "021")].copy()
acs = acs.loc[acs["GEOID"].str.startswith(COUNTY_GEOID_PREFIX, na=False)].copy()
if tracts["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOID in either source")
if set(tracts.GEOID) != set(acs.GEOID):
    raise ValueError(f"Boundary/ACS GEOID mismatch: boundary-only={set(tracts.GEOID)-set(acs.GEOID)}, ACS-only={set(acs.GEOID)-set(tracts.GEOID)}")

x = tracts[["GEOID", "NAME", "ALAND"]].merge(
    acs[["GEOID", "NAME", "total_population_est", "median_household_income_usd_est",
         "poverty_universe_est", "below_poverty_est"]],
    on="GEOID", how="inner", validate="one_to_one", suffixes=("_boundary", "_acs")
)
# The boundary layer NAME is numeric tract label; retain the descriptive ACS NAME.
x["tract_name"] = x["NAME_acs"]
x["eligible"] = x["median_household_income_usd_est"].notna()
x["eligibility_status"] = np.where(x["eligible"], "eligible", "excluded")
x["exclusion_reason"] = np.where(x["eligible"], "", "income_estimate_missing")
x["land_area_sqkm"] = x["ALAND"] / 1_000_000.0

# Guardrail checks on measures used for summaries.
for col in ["total_population_est", "ALAND"]:
    if x[col].isna().any() or (x[col] < 0).any():
        raise ValueError(f"Missing or negative {col} for audited tracts")
if x["total_population_est"].isna().any():
    raise ValueError("Population estimates missing")

cols = ["record_type", "GEOID", "tract_name", "eligibility_status", "eligible",
        "exclusion_reason", "median_household_income_usd_est", "total_population_est",
        "ALAND", "land_area_sqkm", "tract_count"]
rows = []
for _, r in x.sort_values("GEOID").iterrows():
    rows.append({"record_type":"tract", "GEOID":r.GEOID, "tract_name":r.tract_name,
        "eligibility_status":r.eligibility_status, "eligible":bool(r.eligible),
        "exclusion_reason":r.exclusion_reason,
        "median_household_income_usd_est":r.median_household_income_usd_est,
        "total_population_est":int(r.total_population_est), "ALAND":int(r.ALAND),
        "land_area_sqkm":r.land_area_sqkm, "tract_count":1})

# One summary record per status and one countywide reconciliation record.
for status in ["eligible", "excluded", "all"]:
    subset = x if status == "all" else x.loc[x.eligibility_status == status]
    rows.append({"record_type":"summary", "GEOID":"", "tract_name":f"Pinal County — {status}",
        "eligibility_status":status, "eligible":status if status != "all" else "mixed",
        "exclusion_reason":"", "median_household_income_usd_est":np.nan,
        "total_population_est":int(subset.total_population_est.sum()),
        "ALAND":int(subset.ALAND.sum()),
        "land_area_sqkm":float(subset.land_area_sqkm.sum()), "tract_count":int(len(subset))})

out = pd.DataFrame(rows, columns=cols)
OUT.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT / "results.csv", index=False)

# Reconciliation: tract-level rows should exactly match all source records and totals.
tract_rows = out.loc[out.record_type == "tract"]
if len(tract_rows) != len(tracts) or int(tract_rows.tract_count.sum()) != len(tracts):
    raise AssertionError("Tract row/count reconciliation failed")
all_summary = out.loc[(out.record_type == "summary") & (out.eligibility_status == "all")].iloc[0]
if int(all_summary.tract_count) != len(tracts) or int(all_summary.total_population_est) != int(x.total_population_est.sum()) or int(all_summary.ALAND) != int(x.ALAND.sum()):
    raise AssertionError("Countywide summary reconciliation failed")
print(f"Wrote {OUT / 'results.csv'}; {len(tracts)} tracts; "
      f"{int(x.eligible.sum())} eligible, {int((~x.eligible).sum())} excluded")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('created')