import os, textwrap, subprocess, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Join Washington tract geography to ACS estimates for King County.

Run: python analysis.py
Inputs are read-only under AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
GEO_FILE = DATA / "tracts_wa.gpkg"
ACS_FILE = DATA / "acs_wa.csv"

# Read identifiers as text to preserve leading zeroes in FIPS/GEOIDs.
acs = pd.read_csv(ACS_FILE, dtype=str, keep_default_na=False)
geo = gpd.read_file(GEO_FILE)
for col in ("GEOID", "STATEFP", "COUNTYFP", "TRACTCE"):
    geo[col] = geo[col].astype("string").str.strip()

# King County, Washington; select independently in each supplied source.
acs_king = acs.loc[acs["state"].str.zfill(2).eq("53") & acs["county"].str.zfill(3).eq("033")].copy()
geo_king = geo.loc[geo["STATEFP"].str.zfill(2).eq("53") & geo["COUNTYFP"].str.zfill(3).eq("033")].copy()

assert not acs_king["GEOID"].duplicated().any(), "Duplicate ACS GEOID in King County"
assert not geo_king["GEOID"].duplicated().any(), "Duplicate geography GEOID in King County"
acs_keys, geo_keys = set(acs_king.GEOID), set(geo_king.GEOID)
assert acs_keys == geo_keys, f"Key mismatch: ACS-only={sorted(acs_keys-geo_keys)[:5]}, geography-only={sorted(geo_keys-acs_keys)[:5]}"

# Carry geography attributes, but omit polygon geometry because the deliverable is CSV.
geo_cols = ["GEOID", "STATEFP", "COUNTYFP", "TRACTCE", "GEOIDFQ", "NAME", "NAMELSAD", "MTFCC", "FUNCSTAT", "ALAND", "AWATER", "INTPTLAT", "INTPTLON"]
geo_tab = geo_king[geo_cols].rename(columns={"NAME": "geography_name", "NAMELSAD": "geography_name_full"})
acs_cols = ["GEOID", "NAME", "total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
joined = geo_tab.merge(acs_king[acs_cols].rename(columns={"NAME": "acs_name"}), on="GEOID", how="inner", validate="one_to_one")

estimate_cols = ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
for col in estimate_cols:
    # Blank is unavailable; do not coerce it to zero. Preserve source values in numeric form.
    joined[col] = pd.to_numeric(joined[col].replace(r"^\\s*$", pd.NA, regex=True), errors="coerce")

income_ok = joined["median_household_income_usd_est"].notna()
pop_ok = joined["total_population_est"].gt(0)
joined["comparison_eligible"] = income_ok & pop_ok
joined["comparison_status"] = "eligible"
joined.loc[~income_ok & pop_ok, "comparison_status"] = "income_unavailable"
joined.loc[income_ok & ~pop_ok, "comparison_status"] = "no_positive_population"
joined.loc[~income_ok & ~pop_ok, "comparison_status"] = "income_unavailable_no_positive_population"
# Denominator contribution in the eligible population total; excluded records contribute zero.
joined["eligible_population_est"] = joined["total_population_est"].where(joined["comparison_eligible"], 0)

joined = joined.sort_values("GEOID").reset_index(drop=True)
OUT.mkdir(parents=True, exist_ok=True)
result = OUT / "results.csv"
joined.to_csv(result, index=False, na_rep="")

# Reconcile key and population counts before reporting.
assert len(joined) == len(geo_king) == len(acs_king)
assert joined.GEOID.is_unique
eligible_n = int(joined.comparison_eligible.sum())
eligible_pop = int(joined.eligible_population_est.sum())
print(f"King County tracts joined: {len(joined)}; eligible: {eligible_n}; eligible population estimate: {eligible_pop:,}")
print("Status counts:", joined.comparison_status.value_counts().sort_index().to_dict())
print("Excluded tracts:", joined.loc[~joined.comparison_eligible, ["GEOID", "acs_name", "total_population_est", "comparison_status"]].to_dict("records"))
print(f"Wrote {result}")
'''
(w/'analysis.py').write_text(script)
res=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print(res.stdout); print(res.stderr); print('exit',res.returncode)
