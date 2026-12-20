import os
work=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Spearman association of estimated tract income and poverty in King County, WA."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.stats import spearmanr

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
TABLE_PATH = DATA_DIR / "acs_wa.csv"
GEOMETRY_PATH = DATA_DIR / "tracts_wa.gpkg"

# GEOID is retained as text to preserve its fixed-width identifier.
acs = pd.read_csv(TABLE_PATH, dtype={"GEOID": str})
tracts = gpd.read_file(GEOMETRY_PATH, columns=["GEOID", "COUNTYFP", "INTPTLAT"])
tracts["GEOID"] = tract​​s["GEOID"].astype(str).str.zfill(11)
tracts["latitude"] = pd.to_numeric(tracts["INTPTLAT"], errors="coerce")

# King County FIPS is 033; in the state-wide ACS table county is numeric 33.
king_acs = acs.loc[acs["state"].eq(53) & acs["county"].eq(33)].copy()
king_geo = tracts.loc[tracts["COUNTYFP"].astype(str).str.zfill(3).eq("033"),
                      ["GEOID", "latitude"]].copy()
assert king_acs["GEOID"].is_unique and king_geo["GEOID"].is_unique
assert len(king_acs) == len(king_geo), "King County tract coverage mismatch"
joined = king_acs.merge(king_geo, on="GEOID", how="left", validate="one_to_one", indicator=True)
assert joined["_merge"].eq("both").all(), "Unmatched King County tract IDs"
assert joined["latitude"].notna().all(), "Missing tract latitude"

joined["income"] = pd.to_numeric(joined["median_household_income_usd_est"], errors="coerce")
joined["poverty_universe"] = pd.to_numeric(joined["poverty_universe_est"], errors="coerce")
joined["below_poverty"] = pd.to_numeric(joined["below_poverty_est"], errors="coerce")
# Percent is used for readability; a positive scale factor does not change ranks.
valid_denominator = joined["poverty_universe"].gt(0)
valid_counts = (joined["below_poverty"].ge(0) &
                joined["below_poverty"].le(joined["poverty_universe"]))
joined["poverty_rate_pct"] = np.where(
    valid_denominator & valid_counts,
    100 * joined["below_poverty"] / joined["poverty_universe"], np.nan)

# Split at the median latitude among ALL King County tract points (not only
# tracts with complete socioeconomic data); latitude >= median is North.
median_latitude = float(joined["latitude"].median())
joined["latitude_band"] = np.where(joined["latitude"] >= median_latitude, "North", "South")

specs = [("Countywide", joined), ("North (latitude >= median)", joined.loc[joined.latitude_band.eq("North")]),
         ("South (latitude < median)", joined.loc[joined.latitude_band.eq("South")])]
rows = []
for label, frame in specs:
    pair = frame[["income", "poverty_rate_pct"]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(pair) < 2:
        raise ValueError(f"Insufficient complete pairs for {label}")
    result = spearmanr(pair["income"], pair["poverty_rate_pct"], alternative="less")
    # Report conventional two-sided p as well as the pre-specified directional
    # (negative-association) p-value. SciPy's alternative='less' tests rho < 0.
    rows.append({"area": label, "n": int(len(pair)), "spearman_rho": float(result.statistic),
                 "p_two_sided": float(spearmanr(pair["income"], pair["poverty_rate_pct"]).pvalue),
                 "p_one_sided_negative": float(result.pvalue)})

results = pd.DataFrame(rows)
results.to_csv(OUT_DIR / "association_checks.csv", index=False, float_format="%.10g")
print(results.to_string(index=False))
print(f"King County tracts: {len(joined)}; median tract latitude: {median_latitude:.7f}")
print("Complete-case exclusions countywide:", len(joined) - rows[0]["n"])
print("Missing income:", int(joined.income.isna().sum()),
      "; invalid/zero poverty denominator or counts:", int(joined.poverty_rate_pct.isna().sum()))
'''
# fix inadvertent zero-width typo
script=script.replace('tract​​s','tracts')
open(os.path.join(work,'analysis.py'),'w').write(script)
print('created', os.path.join(work,'analysis.py'))