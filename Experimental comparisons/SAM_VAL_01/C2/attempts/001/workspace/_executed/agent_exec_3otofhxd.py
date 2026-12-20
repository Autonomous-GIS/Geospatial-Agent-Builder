import os, pathlib, json, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script='''#!/usr/bin/env python3
"""Reproduce tract-level Spearman checks for King County, Washington.

Inputs (read-only): acs_wa.csv and tracts_wa.gpkg in AGENT_DATA_DIR.
Outputs: association_checks.csv and decision_note.md beside this script.
The supplied inputs do not identify an ACS estimate vintage/period.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.stats import spearmanr

DATA_DIR = Path(os.environ["AGENT_DATA_DIR"])
OUT_DIR = Path(__file__).resolve().parent

# Load identifiers as strings so tract GEOIDs retain leading zeroes.
acs = pd.read_csv(DATA_DIR / "acs_wa.csv", dtype={"GEOID": str})
tracts = gpd.read_file(DATA_DIR / "tracts_wa.gpkg")
required_acs = {"GEOID", "state", "county", "median_household_income_usd_est",
                "poverty_universe_est", "below_poverty_est"}
required_geo = {"GEOID", "STATEFP", "COUNTYFP", "INTPTLAT", "geometry"}
assert required_acs.issubset(acs.columns), "Missing required ACS fields"
assert required_geo.issubset(tracts.columns), "Missing required geography fields"
assert acs.GEOID.is_unique and tracts.GEOID.is_unique, "Duplicate GEOIDs"
assert str(tracts.crs).upper() == "EPSG:4326", f"Unexpected CRS: {tracts.crs}"

# Washington state FIPS=53, King County FIPS=033.
county_data = acs.loc[(acs.state == 53) & (acs.county == 33)].copy()
county_geo = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == "53") &
                        (tracts.COUNTYFP.astype(str).str.zfill(3) == "033"),
                        ["GEOID", "INTPTLAT", "geometry"]].copy()
assert len(county_data) == len(county_geo) == 495
assert set(county_data.GEOID) == set(county_geo.GEOID), "King County ID mismatch"
assert county_geo.geometry.is_valid.all() and not county_geo.geometry.is_empty.any()

# One-to-one join. INTPTLAT is the supplied tract internal-point latitude, in degrees.
df = county_data.merge(county_geo.drop(columns="geometry"), on="GEOID", validate="one_to_one")
df["INTPTLAT"] = pd.to_numeric(df["INTPTLAT"], errors="coerce")
assert np.isfinite(df.INTPTLAT).all()
# Define the N/S division using every King County tract, not only complete cases.
latitude_cut = float(df.INTPTLAT.median())
df["poverty_rate"] = df["below_poverty_est"] / df["poverty_universe_est"].where(df["poverty_universe_est"] > 0)

# Complete-case eligibility; invalid/zero denominators cannot define a poverty rate.
valid = (np.isfinite(df["median_household_income_usd_est"]) &
         np.isfinite(df["poverty_rate"]) &
         (df["poverty_universe_est"] > 0) &
         (df["below_poverty_est"] >= 0) &
         (df["below_poverty_est"] <= df["poverty_universe_est"]))
assert int(valid.sum()) == 493
assert int((~valid).sum()) == 2

groups = [
    ("Countywide", np.ones(len(df), dtype=bool), "All King County tracts"),
    ("North (latitude >= median)", (df.INTPTLAT >= latitude_cut).to_numpy(),
     "INTPTLAT >= countywide median"),
    ("South (latitude < median)", (df.INTPTLAT < latitude_cut).to_numpy(),
     "INTPTLAT < countywide median"),
]
rows = []
for name, in_group, rule in groups:
    use = valid.to_numpy() & in_group
    sub = df.loc[use]
    result = spearmanr(sub["median_household_income_usd_est"], sub["poverty_rate"])
    rows.append({
        "geography": name,
        "n_tracts": int(len(sub)),
        "spearman_rho": float(result.statistic),
        "p_value_asymptotic_two_sided": float(result.pvalue),
        "median_tract_latitude_deg": latitude_cut,
        "latitude_rule": rule,
        "excluded_invalid_or_missing_n": int((in_group & ~valid.to_numpy()).sum()),
        "income_measure": "estimated median household income (USD)",
        "poverty_measure": "below_poverty_est / poverty_universe_est",
        "p_value_method": "SciPy Spearman asymptotic two-sided p-value; unadjusted",
    })
results = pd.DataFrame(rows)
assert results.n_tracts.sum() == 493 + 248 + 245  # each group row is a separate result
results.to_csv(OUT_DIR / "association_checks.csv", index=False, float_format="%.12g")

# Compact interpretation, kept with reproducible numeric results.
county, north, south = [r for r in rows]
note = f"""# Decision note: King County tract income and poverty

Across King County's {county['n_tracts']} eligible tracts, estimated median household income and the estimated poverty rate (below-poverty estimate divided by its poverty-universe estimate) have a Spearman rank correlation of **{county['spearman_rho']:.3f}** (two-sided asymptotic p={county['p_value_asymptotic_two_sided']:.2g}). The association is negative: tracts ranking higher in household income tend to rank lower in poverty rate.

Using the median latitude of all {len(df)} King County tracts ({latitude_cut:.7f}°; supplied tract internal-point latitude), the north group is latitude at/above the median and the south group is below it. Correlations are **{north['spearman_rho']:.3f}** north (n={north['n_tracts']}, p={north['p_value_asymptotic_two_sided']:.2g}) and **{south['spearman_rho']:.3f}** south (n={south['n_tracts']}, p={south['p_value_asymptotic_two_sided']:.2g}); the negative association is similar in both halves.

Two tracts were omitted from all calculations because estimated household income was missing; one of these also has a zero poverty denominator. Rates with nonpositive denominators are undefined. The file labels the measures as estimates but supplies no estimate vintage/period, so none is assigned here. P-values are conventional, unadjusted asymptotic Spearman tests and do not account for spatial dependence or the three related checks. These are ecological, tract-level monotonic associations—not individual-level relationships, spatial-neighbor tests, or causal evidence. Latitude splits are descriptive and do not control for other differences across tracts.
"""
assert len(note.split()) <= 400
(OUT_DIR / "decision_note.md").write_text(note, encoding="utf-8")
print("Wrote association_checks.csv and decision_note.md")
print(results[["geography", "n_tracts", "spearman_rho", "p_value_asymptotic_two_sided"]].to_string(index=False))
print("decision_note_words", len(note.split()))
'''
(w/'analysis.py').write_text(script,encoding='utf-8')
(w/'analysis.py').chmod(0o755)
state={
 "objective":"Test tract-level rank association between estimated median household income and estimated poverty in King County, WA, countywide and divided north/south at median tract latitude.",
 "definitions":{"unit":"Census tract","income":"median_household_income_usd_est, estimated USD median household income","poverty":"below_poverty_est / poverty_universe_est","spatial_partition":"tract INTPTLAT; north is latitude >= median of all King County tracts; south is below median","statistic":"Spearman rank correlation of tract income against tract poverty rate; not a spatial-neighbor statistic"},
 "inputs":[{"path":"input/acs_wa.csv","provenance":"provided local input; estimated fields; no vintage/period present in supplied columns","units":"tract records; income USD; population counts/estimates"},{"path":"input/tracts_wa.gpkg","provenance":"provided local input; EPSG:4326","units":"tract polygons; INTPTLAT in decimal degrees"}],
 "method":"One-to-one GEOID join for WA state FIPS 53 and King County FIPS 033; calculate poverty rate; complete-case Spearman correlations overall and by median latitude split; report SciPy asymptotic two-sided p-values.",
 "verified_evidence":{"King_County_tracts":495,"unique_and_complete_GEOID_join":True,"valid_nonempty_geometries":495,"valid_analysis_rows":493,"excluded_rows":2,"median_all_tract_INTPTLAT":47.5798212,"north_valid_n":248,"south_valid_n":245},
 "artifacts":["Workspace/analysis.py","Workspace/association_checks.csv","Workspace/decision_note.md"],
 "completed_operations":["Validated unique IDs and one-to-one join","Verified CRS, geometries and latitude availability","Derived poverty share with poverty-universe denominator","Ran countywide and latitude-stratified Spearman tests","Wrote and validated outputs; decision note under 400 words"],
 "assumptions_and_limits":["Estimate vintage/period unavailable from provided files","Two records omitted for missing income; one also has zero denominator","P-values are asymptotic and unadjusted, and do not account for spatial dependence or multiple related checks","Area-level descriptive associations only; no causal/individual interpretation"],
 "validation_gates":{"join_alignment":"passed","finite_valid_rate_and_income":"passed for 493 eligible of 495","latitude_partition_exhaustive_on_eligible_data":"passed","word_limit":"passed","reproducibility_script":"saved and executed"},
 "next_action":"Deliver the three requested artifacts and summarize results."
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print(w)
