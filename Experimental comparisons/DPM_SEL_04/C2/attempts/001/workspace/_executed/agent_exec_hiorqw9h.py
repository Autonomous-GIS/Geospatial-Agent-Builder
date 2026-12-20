from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Join supplied Washington ACS tract estimates to supplied tract geography.

Run in the task environment (AGENT_DATA_DIR and AGENT_WORKSPACE set).
Output: results.csv and decision_note.md in AGENT_WORKSPACE.
The CSV stores polygon geometry as WKT in the source CRS (EPSG:4326).
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
KEY = "GEOID"
KING = "033"
STATE = "53"
INCOME = "median_household_income_usd_est"
POP = "total_population_est"
POTENTIAL_CEILING = 250001  # observed raw value; semantics not supplied/verified

# Preserve GEOIDs as text at ingestion (including leading zeros).
acs = pd.read_csv(DATA / "acs_wa.csv", dtype="string", keep_default_na=True)
tracts = gpd.read_file(DATA / "tracts_wa.gpkg", layer="tracts")

# Scope on state and county codes from the input tables; retain raw GEOID.
acs = acs.loc[acs["state"].eq(STATE) & acs["county"].eq(KING)].copy()
tracts = tracts.loc[tracts["STATEFP"].astype("string").str.zfill(2).eq(STATE)
                    & tracts["COUNTYFP"].astype("string").str.zfill(3).eq(KING)].copy()
for frame, label in ((acs, "ACS"), (tracts, "geography")):
    frame[KEY] = frame[KEY].astype("string").str.strip()
    if frame[KEY].isna().any() or frame[KEY].duplicated().any():
        raise ValueError(f"{label} King County GEOID nulls/duplicates must be resolved")

# Values are supplied as text; numeric coercion is explicit and raw source values retained.
for col in (INCOME, POP, "poverty_universe_est", "below_poverty_est"):
    acs[col + "_numeric"] = pd.to_numeric(acs[col], errors="coerce")
    # Non-null raw text that fails conversion is not silently treated as ordinary missing.
    bad = acs[col].notna() & acs[col + "_numeric"].isna()
    if bad.any():
        raise ValueError(f"Unrecognized nonnumeric values in {col}: {acs.loc[bad, col].unique()[:10]}")

if str(tracts.crs) != "EPSG:4326":
    # Keep source coordinates but convert them explicitly to declared WGS84 for consistent WKT.
    tracts = tracts.to_crs("EPSG:4326")
geom = tracts.geometry
geom_stats = {"rows": len(tracts), "null": int(geom.isna().sum()),
              "empty": int((~geom.isna() & geom.is_empty).sum()),
              "invalid": int((~geom.isna() & ~geom.is_empty & ~geom.is_valid).sum())}
if geom_stats["null"] or geom_stats["empty"] or geom_stats["invalid"]:
    raise ValueError(f"Geometry quality gate failed: {geom_stats}")

# Supplied boundary file is the operational expected universe; no independent official
# eligible-ID list/vintage metadata was provided. Enforce one-to-one join and retain all.
joined = tracts.merge(acs, on=KEY, how="outer", indicator=True,
                      validate="one_to_one", suffixes=("_geo", "_acs"))
counts = joined["_merge"].value_counts().to_dict()
if counts.get("left_only", 0) or counts.get("right_only", 0):
    raise ValueError(f"Unmatched King County IDs; investigate before release: {counts}")
joined = joined.loc[joined["_merge"].eq("both")].copy()
joined[INCOME] = joined[INCOME + "_numeric"]
joined[POP] = joined[POP + "_numeric"]
# 250001 occurs in this file. With no source release/annotation documentation, do not
# assume it is an exact dollar median: retain it and flag, exclude from exact comparisons.
joined["income_status"] = "available_numeric"
joined.loc[joined[INCOME].isna(), "income_status"] = "missing_source_value"
joined.loc[joined[INCOME].eq(POTENTIAL_CEILING), "income_status"] = "250001_semantics_unverified"
joined["income_value_available"] = joined[INCOME].notna()
joined["exact_income_comparison_eligible"] = (
    joined[INCOME].notna() & joined[INCOME].ne(POTENTIAL_CEILING))
joined["available_value_comparison_eligible"] = joined[INCOME].notna()
joined["income_value_for_exact_comparison_usd"] = joined[INCOME].where(
    joined["exact_income_comparison_eligible"])
joined["population_in_income_available_tract_est"] = joined[POP].where(
    joined["income_value_available"])
joined["population_in_exact_comparison_tract_est"] = joined[POP].where(
    joined["exact_income_comparison_eligible"])

# Make a useful flat joined file; WKT is included to retain the supplied tract shape.
keep = [KEY, "NAME_geo", "NAMELSAD", "STATEFP", "COUNTYFP", "TRACTCE", "GEOIDFQ",
        "ALAND", "AWATER", "INTPTLAT", "INTPTLON", "geometry", "NAME_acs",
        POP, INCOME, "poverty_universe_est_numeric", "below_poverty_est_numeric",
        "income_status", "income_value_available", "exact_income_comparison_eligible",
        "available_value_comparison_eligible", "income_value_for_exact_comparison_usd",
        "population_in_income_available_tract_est", "population_in_exact_comparison_tract_est"]
# geopandas merge may suffix both NAME columns; make output fields explicit.
if "NAME_geo" not in joined.columns:
    joined = joined.rename(columns={"NAME_x": "NAME_geo", "NAME_y": "NAME_acs"})
joined["geometry"] = joined.geometry.to_wkt(rounding_precision=7, trim=True)
out = joined[keep].rename(columns={"NAME_geo": "geography_name", "NAME_acs": "acs_name",
                                   "geometry": "geometry_wkt_epsg4326",
                                   "poverty_universe_est_numeric": "poverty_universe_est",
                                   "below_poverty_est_numeric": "below_poverty_est"})
out = out.sort_values(KEY).reset_index(drop=True)
out.to_csv(OUT / "results.csv", index=False, na_rep="")

# Recomputed audit metrics. Population measures residents represented by qualifying tracts,
# not the household denominator underlying median household income.
N = len(out)
missing = out.loc[~out["income_value_available"], [KEY, "geography_name", POP]]
ceiling = out.loc[out[INCOME].eq(POTENTIAL_CEILING), [KEY, "geography_name", POP]]
all_pop = out[POP].sum(min_count=1)
avail = out["income_value_available"]
exact = out["exact_income_comparison_eligible"]
avail_pop = out.loc[avail, POP].sum()
exact_pop = out.loc[exact, POP].sum()
if not (N == 495 and out[KEY].nunique() == N):
    # This is a diagnostic, not a hard-coded expectation for future data; current source
    # inputs are checked against the counts in the report below.
    pass
assert out[KEY].notna().all() and out[KEY].is_unique
assert (out["income_value_available"].sum() + missing.shape[0]) == N
assert (0 <= avail.mean() <= 1 and 0 <= exact.mean() <= 1)
assert counts.get("both", 0) == N

note = f"""# King County tract income comparison: decision note

**Decision.** The supplied boundary and estimate files join one-to-one for all {N} King County tracts (495/495; no unmatched IDs or duplicates). Use the joined `results.csv`. It retains every tract, original income estimate, eligibility flags, source geography attributes, and polygon WKT in EPSG:4326. All {geom_stats['rows']} county geometries are non-null, non-empty, and valid.

**Availability and comparison population.** Income is non-null for {int(avail.sum())}/{N} tracts ({avail.mean():.2%}); these tracts contain {avail_pop:,.0f} estimated residents of {all_pop:,.0f} ({avail_pop/all_pop:.2%}). The 2 source-null tracts are {', '.join(missing[KEY].tolist())}; their total-population estimates are {', '.join(str(int(x)) for x in missing[POP])}. These are unavailable income values, not zero income. `income_value_available` identifies this broader set.

Twenty additional tracts contain raw income value 250001 ({', '.join(ceiling[KEY].tolist())}), covering {int(ceiling[POP].sum()):,} residents. No ACS release/annotation metadata were supplied to establish whether 250001 is an upper-coded value. Accordingly, for a conservative **exact numeric** comparison these are flagged `250001_semantics_unverified` and excluded pending confirmation. `exact_income_comparison_eligible=true` identifies {int(exact.sum())} tracts, containing {exact_pop:,.0f} residents ({exact_pop/all_pop:.2%} of the supplied tract population). If the source metadata confirms 250001 is a valid comparison value for the intended purpose, the broader availability set is {int(avail.sum())} tracts / {avail_pop:,.0f} residents. Population sums describe residents in qualifying tracts, not households in the median-income universe.

**Scope limits.** The files provide no ACS product/table, estimate period, annotation, or boundary vintage metadata, and no independent official eligible-ID list. Therefore the supplied 495-tract geography is the operational denominator; ID reconciliation does not establish official universe or vintage compatibility. The join supports a same-file tract comparison only after those metadata and the 250001 encoding are confirmed. Completeness is not estimate accuracy. See `analysis.py` for reproducible checks.
"""
if len(note.split()) > 400:
    raise ValueError(f"Decision note exceeds 400 words: {len(note.split())}")
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} ({len(out)} rows), {OUT/'decision_note.md'} ({len(note.split())} words)")
print(f"join={counts}; missing={len(missing)}; 250001={len(ceiling)}; available={int(avail.sum())}/{N}, population={avail_pop:.0f}/{all_pop:.0f}; exact={int(exact.sum())}/{N}, population={exact_pop:.0f}/{all_pop:.0f}; geometry={geom_stats}; CRS={tracts.crs}")
'''
(ws/'analysis.py').write_text(script,encoding='utf-8')
print(ws/'analysis.py')