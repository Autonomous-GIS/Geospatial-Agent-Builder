from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""King County tract-level income/poverty Spearman checks.

Reads acs_wa.csv and tracts_wa.gpkg from AGENT_DATA_DIR and writes
association_checks.csv and decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
from scipy.stats import spearmanr

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str})
tracts = gpd.read_file(
    DATA / "tracts_wa.gpkg", columns=["GEOID", "INTPTLAT"]
)
# GEOID 53033 identifies King County, Washington. Keep the full geography
# for the latitude median; analysis rows are complete-case eligible below.
king_acs = acs.loc[acs["GEOID"].str.startswith("53033")].copy()
king_geo = tracts.loc[tracts["GEOID"].str.startswith("53033"), ["GEOID", "INTPTLAT"]].copy()
if king_acs["GEOID"].duplicated().any() or king_geo["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs found")
joined = king_acs.merge(king_geo, on="GEOID", how="outer", validate="one_to_one", indicator=True)
if not joined["_merge"].eq("both").all():
    raise ValueError("ACS and tract geographies do not match one-to-one")
joined["latitude"] = pd.to_numeric(joined["INTPTLAT"].astype(str).str.replace("+", "", regex=False), errors="coerce")
if joined["latitude"].isna().any():
    raise ValueError("Missing/invalid tract representative-point latitude")
median_latitude = float(joined["latitude"].median())
joined["poverty_rate"] = joined["below_poverty_est"] / joined["poverty_universe_est"]
# Strictly north of the median latitude is North; the median tract itself,
# and all tracts south of it, are in South (at/below median).
groups = [
    ("Countywide", joined),
    ("North", joined.loc[joined["latitude"] > median_latitude]),
    ("South (at/below median)", joined.loc[joined["latitude"] <= median_latitude]),
]
rows = []
for label, frame in groups:
    valid = frame.loc[
        frame["median_household_income_usd_est"].notna()
        & frame["poverty_rate"].notna()
        & frame["poverty_universe_est"].gt(0)
        & frame["below_poverty_est"].ge(0)
    ]
    result = spearmanr(valid["median_household_income_usd_est"], valid["poverty_rate"])
    rows.append({
        "area": label,
        "n_tracts": int(len(valid)),
        "spearman_rho": float(result.statistic),
        "p_value_two_sided": float(result.pvalue),
        "median_tract_latitude": median_latitude,
    })

results = pd.DataFrame(rows)
results.to_csv(OUT / "association_checks.csv", index=False, float_format="%.12g")

county, north, south = rows
note = f"""# King County tract association check

Tract-level Spearman rank correlations compare estimated median household income with the estimated poverty rate (below-poverty estimate / poverty-universe estimate). The poverty rate, rather than the raw count below poverty, makes tract poverty comparable across different population sizes.

The countywide association is negative (\\u03c1 = {county['spearman_rho']:.3f}, n = {county['n_tracts']}, two-sided p = {county['p_value_two_sided']:.3g}). It is also negative north of the median tract latitude (\\u03c1 = {north['spearman_rho']:.3f}, n = {north['n_tracts']}, p = {north['p_value_two_sided']:.3g}) and south of or at that latitude (\\u03c1 = {south['spearman_rho']:.3f}, n = {south['n_tracts']}, p = {south['p_value_two_sided']:.3g}). Thus, in these tract-level data, higher estimated income tends to accompany a lower estimated poverty rate both countywide and in each latitude half.

The split uses the median latitude ({median_latitude:.7f} degrees) of King County tract representative points (INTPTLAT): North is strictly above it; South includes the median and all lower latitudes. Correlations use complete eligible records; one tract with missing income and a zero poverty denominator is excluded, and the median latitude is calculated from all county tracts. P-values are nominal and do not account for spatial dependence. These ecological associations are not causal or household-level conclusions.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(results.to_string(index=False))
print(f"Wrote outputs to {OUT}")
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')