import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Audit tract-level income-comparison eligibility for Pinal County, AZ.

Eligibility is a data-availability rule: a tract qualifies only when its ACS
median household income estimate is finite and non-null. This is not an income
threshold or a determination of program/benefit eligibility.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
ACS_PATH = DATA / "acs_az.csv"
TRACTS_PATH = DATA / "tracts_az.gpkg"

acs = pd.read_csv(ACS_PATH, dtype={"GEOID": "string"})
tracts = gpd.read_file(TRACTS_PATH)

# Arizona (04), Pinal County (021). Normalize IDs as 11-character Census GEOIDs.
acs["GEOID11"] = acs["GEOID"].str.replace(r"\.0$", "", regex=True).str.zfill(11)
pinal_acs = acs.loc[(acs["state"] == 4) & (acs["county"] == 21)].copy()
pinal_geo = tracts.loc[
    (tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "021")
].copy()

if pinal_acs.empty or pinal_geo.empty:
    raise ValueError("Pinal County records were not found in both input files")
if pinal_acs["GEOID11"].duplicated().any() or pinal_geo["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs found; refusing ambiguous join")

# Every polygon tract and every ACS tract must match exactly before reporting.
joined = pinal_acs.merge(
    pinal_geo[["GEOID", "ALAND"]], left_on="GEOID11", right_on="GEOID",
    how="outer", indicator=True, validate="one_to_one"
)
if not joined["_merge"].eq("both").all():
    unmatched = joined.loc[joined["_merge"] != "both", ["GEOID11", "GEOID", "_merge"]]
    raise ValueError(f"ACS/geography tract sets do not match: {unmatched.to_dict('records')}")
joined = joined.drop(columns=["_merge", "GEOID"])
joined["land_area_m2"] = pd.to_numeric(joined["ALAND"], errors="coerce")
joined["population"] = pd.to_numeric(joined["total_population_est"], errors="coerce")
income = pd.to_numeric(joined["median_household_income_usd_est"], errors="coerce")
if joined["population"].isna().any() or joined["land_area_m2"].isna().any():
    raise ValueError("Population or land area is missing; totals would be incomplete")
if (joined["land_area_m2"] < 0).any():
    raise ValueError("Negative land area encountered")
joined["median_household_income_usd_est"] = income
joined["eligible"] = income.notna() & np.isfinite(income)
joined["eligibility"] = np.where(joined["eligible"], "eligible", "excluded")
joined["exclusion_reason"] = np.where(
    joined["eligible"], "", "median_household_income_usd_est missing or non-finite"
)
joined["land_area_km2"] = joined["land_area_m2"] / 1_000_000
joined = joined.sort_values("GEOID11")

columns = ["record_type", "GEOID11", "NAME", "eligibility", "exclusion_reason",
           "total_population_est", "median_household_income_usd_est",
           "land_area_m2", "land_area_km2", "tract_count"]
rows = []
for _, r in joined.iterrows():
    rows.append({
        "record_type": "tract", "GEOID11": r["GEOID11"], "NAME": r["NAME"],
        "eligibility": r["eligibility"], "exclusion_reason": r["exclusion_reason"],
        "total_population_est": r["population"],
        "median_household_income_usd_est": r["median_household_income_usd_est"],
        "land_area_m2": r["land_area_m2"], "land_area_km2": r["land_area_km2"],
        "tract_count": 1,
    })
for group, mask in [("eligible", joined["eligible"]), ("excluded", ~joined["eligible"]), ("all", pd.Series(True, index=joined.index))]:
    subset = joined.loc[mask]
    rows.append({
        "record_type": "summary", "GEOID11": "", "NAME": "",
        "eligibility": group, "exclusion_reason": "",
        "total_population_est": subset["population"].sum(),
        "median_household_income_usd_est": np.nan,
        "land_area_m2": subset["land_area_m2"].sum(),
        "land_area_km2": subset["land_area_m2"].sum() / 1_000_000,
        "tract_count": len(subset),
    })
result = pd.DataFrame(rows, columns=columns)
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'} ({len(joined)} tract records plus 3 summaries)")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))