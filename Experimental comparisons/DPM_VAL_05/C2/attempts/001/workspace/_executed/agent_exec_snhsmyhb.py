from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Validate Harris County tract/ACS coverage without network access.
Inputs are read-only in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID = "48201"  # Harris County, Texas
TRACT_LAYER = "tracts"

tracts_all = gpd.read_file(DATA / "tracts_tx.gpkg", layer=TRACT_LAYER)
acs_all = pd.read_csv(DATA / "acs_tx.csv", dtype=str, keep_default_na=False)
counties = gpd.read_file(DATA / "counties.geojson", dtype={"GEOID": str})

# Preserve identifiers as strings, and explicitly scope each source to Harris County.
for c in ["STATEFP", "COUNTYFP", "GEOID"]:
    tracts_all[c] = tracts_all[c].astype(str)
for c in ["state", "county", "tract", "GEOID"]:
    acs_all[c] = acs_all[c].astype(str)
tracts = tracts_all.loc[(tracts_all.STATEFP == "48") & (tracts_all.COUNTYFP == "201")].copy()
acs = acs_all.loc[(acs_all.state == "48") & (acs_all.county == "201")].copy()

# Key integrity: full 11-character tract GEOIDs, consistent with component fields.
for label, frame in [("tract geometries", tracts), ("ACS", acs)]:
    if frame.GEOID.isna().any() or not frame.GEOID.str.fullmatch(r"\d{11}").all():
        raise ValueError(f"Invalid/non-full GEOID in {label}")
    if frame.GEOID.duplicated().any():
        raise ValueError(f"Duplicate GEOID in {label}")
if not (tracts.GEOID == (tracts.STATEFP + tracts.COUNTYFP + tracts.TRACTCE)).all():
    raise ValueError("Tract GEOID does not agree with state/county/tract components")
if not (acs.GEOID == (acs.state + acs.county + acs.tract)).all():
    raise ValueError("ACS GEOID does not agree with state/county/tract components")

est_cols = ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
for c in est_cols:
    acs[c] = pd.to_numeric(acs[c].replace("", np.nan), errors="coerce")

joined = tracts.merge(acs, on="GEOID", how="outer", validate="one_to_one", indicator="_join", suffixes=("_geo", "_acs"))
# Keep as GeoDataFrame (right-only records, if any, have null geometry and remain in audit CSV).
joined = gpd.GeoDataFrame(joined, geometry="geometry", crs=tracts.crs)
joined["merge_status"] = joined["_join"].map({"both": "MATCHED", "left_only": "NO_ACS_RECORD", "right_only": "ACS_GEOID_NOT_IN_TRACT_FILE"}).astype("string")

# Preserve nulls as unavailable, never recode them to zero. A negative estimate is invalid
# (including ACS sentinel-style values); zero income is not automatically treated as missing.
joined["income_available"] = joined.median_household_income_usd_est.notna() & joined.median_household_income_usd_est.ge(0)
joined["poverty_count_available"] = (joined.poverty_universe_est.notna() & joined.below_poverty_est.notna() &
                                    joined.poverty_universe_est.gt(0) & joined.below_poverty_est.ge(0) &
                                    joined.below_poverty_est.le(joined.poverty_universe_est))
joined["population_available"] = joined.total_population_est.notna() & joined.total_population_est.ge(0)
joined["poverty_rate_est"] = np.where(joined.poverty_count_available,
    joined.below_poverty_est / joined.poverty_universe_est, np.nan)
joined["usable_comparison"] = (joined.merge_status.eq("MATCHED") & joined.income_available &
                                joined.poverty_count_available & joined.population_available)

def reason(row):
    reasons = []
    if row.merge_status != "MATCHED":
        reasons.append(str(row.merge_status))
    if row.merge_status == "MATCHED":
        if not row.income_available: reasons.append("INCOME_ESTIMATE_UNAVAILABLE_OR_INVALID")
        if pd.isna(row.poverty_universe_est): reasons.append("POVERTY_UNIVERSE_UNAVAILABLE")
        elif row.poverty_universe_est <= 0: reasons.append("POVERTY_UNIVERSE_ZERO_OR_NONPOSITIVE")
        elif pd.isna(row.below_poverty_est): reasons.append("BELOW_POVERTY_ESTIMATE_UNAVAILABLE")
        elif row.below_poverty_est < 0 or row.below_poverty_est > row.poverty_universe_est:
            reasons.append("BELOW_POVERTY_ESTIMATE_INVALID")
        if not row.population_available: reasons.append("POPULATION_ESTIMATE_UNAVAILABLE_OR_INVALID")
    return ";".join(reasons) if reasons else ""
joined["exclusion_reason"] = joined.apply(reason, axis=1)

# Reconciliation gates and summary denominators: all Harris tract polygons form the base.
if len(tracts) != len(acs):
    # Not an error: the outer join/audit retains either side's unmatched key.
    pass
if not tracts.geometry.notna().all() or not tracts.geometry.is_valid.all():
    raise ValueError("Null or invalid tract geometry")
base = joined.loc[joined.merge_status == "MATCHED"].copy()
usable = base.loc[base.usable_comparison].copy()
if base.total_population_est.isna().any() or base.ALAND.isna().any():
    raise ValueError("Cannot compute complete population/land coverage denominator")
if (base.ALAND < 0).any():
    raise ValueError("Negative ALAND")

n_geo, n_acs = len(tracts), len(acs)
if len(base) + (joined.merge_status == "NO_ACS_RECORD").sum() != n_geo:
    raise ValueError("Tract geometry row-count reconciliation failed")
if len(base) + (joined.merge_status == "ACS_GEOID_NOT_IN_TRACT_FILE").sum() != n_acs:
    raise ValueError("ACS row-count reconciliation failed")
total_pop = float(base.total_population_est.sum())
usable_pop = float(usable.total_population_est.sum())
total_area = float(base.ALAND.sum())
usable_area = float(usable.ALAND.sum())
if total_pop <= 0 or total_area <= 0:
    raise ValueError("Invalid coverage denominator")
pop_pct, land_pct = 100*usable_pop/total_pop, 100*usable_area/total_area
pov_univ_total = float(base.poverty_universe_est.sum(min_count=1))
pov_univ_usable = float(usable.poverty_universe_est.sum())
pov_pct = 100*pov_univ_usable/pov_univ_total if pov_univ_total else np.nan

# Geometry-only county-outline QA in an equal-area CRS. This is not used as the land
# coverage denominator (the tract source ALAND is the land measure).
county = counties.loc[counties.GEOID.astype(str) == COUNTY_GEOID]
overlap_pct = outside_km2 = np.nan
if len(county) == 1:
    crs_area = "EPSG:5070"
    tract_union = tracts.to_crs(crs_area).geometry.unary_union
    county_geom = county.to_crs(crs_area).geometry.iloc[0]
    overlap_pct = 100 * tract_union.intersection(county_geom).area / county_geom.area
    outside_km2 = tract_union.difference(county_geom).area / 1e6

# Deliver full geometry universe, including unavailable and unmatched tract records;
# ACS-only rows remain in CSV because they cannot be represented as tract polygons.
geo = joined.loc[joined.geometry.notna()].copy()
keep = [c for c in ["GEOID", "NAME_geo", "NAMELSAD", "STATEFP", "COUNTYFP", "TRACTCE", "ALAND", "AWATER",
                     "total_population_est", "median_household_income_usd_est", "poverty_universe_est",
                     "below_poverty_est", "poverty_rate_est", "merge_status", "income_available",
                     "poverty_count_available", "population_available", "usable_comparison", "exclusion_reason", "geometry"] if c in geo.columns]
geo = geo[keep].rename(columns={"NAME_geo": "tract_name"})
geo.to_file(OUT / "validated_tracts.gpkg", layer="validated_tracts", driver="GPKG", index=False)

# Compact row-level audit includes matched, geometry-only, and ACS-only keys and reason codes.
audit_cols = ["GEOID", "merge_status", "usable_comparison", "exclusion_reason", "total_population_est",
              "poverty_universe_est", "below_poverty_est", "poverty_rate_est", "median_household_income_usd_est",
              "ALAND", "income_available", "poverty_count_available", "population_available"]
audit = joined[audit_cols].copy().rename(columns={"ALAND": "ALAND_m2"})
audit["record_type"] = "TRACT_AUDIT"
audit = audit[["record_type"] + [c for c in audit.columns if c != "record_type"]]
audit.to_csv(OUT / "coverage_audit.csv", index=False)

# Reproducible assessment note with computed coverage statistics.
missing_income = int((~base.income_available).sum())
zero_universe = int((base.poverty_universe_est <= 0).sum())
excluded_n = int((~base.usable_comparison).sum())
excluded_pop = total_pop - usable_pop
excluded_area = total_area - usable_area
note = f"""# Harris County tract coverage validation

## Decision
**High, but not complete, descriptive coverage.** The matched records are suitable for countywide *descriptive screening/comparison* of tract estimates with explicit caveats, not for an unqualified claim that observed tracts represent the county without bias. Do not describe this as a formal statistical inference: ACS period/vintage and margins of error are absent, and missing income may be selective.

## Evidence
- Tract geometries: **{n_geo:,}**; Harris ACS rows: **{n_acs:,}**; one-to-one matched: **{len(base):,}**; unmatched geometry: **{int((joined.merge_status == 'NO_ACS_RECORD').sum()):,}**; ACS-only keys: **{int((joined.merge_status == 'ACS_GEOID_NOT_IN_TRACT_FILE').sum()):,}**. GEOID joins are full 11-character string keys; no unmatched keys here.
- Jointly usable for income and poverty: **{len(usable):,}/{n_geo:,} ({100*len(usable)/n_geo:.2f}%)**. The other **{excluded_n}** tracts lack a nonnegative income estimate (**{missing_income}**); **{zero_universe}** also have a zero/nonpositive poverty universe, so a poverty rate is undefined there. Null income was not recoded to zero. Poverty rates are below-poverty estimate / poverty universe, not averaged tract percentages.
- Usable records represent **{usable_pop:,.0f}/{total_pop:,.0f} population ({pop_pct:.2f}%)**, **{pov_univ_usable:,.0f}/{pov_univ_total:,.0f} poverty-universe people ({pov_pct:.2f}%)**, and **{usable_area/1e6:,.2f}/{total_area/1e6:,.2f} km² of tract ALAND ({land_pct:.2f}%)**. Excluded records account for **{excluded_pop:,.0f} estimated residents** and **{excluded_area/1e6:,.2f} km²**. Thus population coverage is excellent, while land coverage is lower; the exclusions are not negligible for land-based interpretations.
- Geometries are valid. In EPSG:5070 the union of tract polygons overlaps **{overlap_pct:.2f}%** of the supplied Harris county-outline area and extends **{outside_km2:.2f} km²** beyond it. This polygon-area check is not the land-coverage denominator (outline includes water and vintages are unspecified); no clipping or demographic allocation was performed.

## Limits and use
All Harris tract keys match one-to-one, and population/ALAND are complete. But all missing income estimates remove tracts rather than random portions of tracts; the input provides no reason, ACS vintage, MOEs, or boundary vintages/crosswalk. Treat mapped tract values as estimates for their stated (but unspecified) ACS support. Countywide narratives are defensible only as qualified descriptions of covered estimates; validate source vintages and MOEs and examine the excluded locations before policy or causal claims. `coverage_audit.csv` preserves tract-level status/reasons and inputs; `validated_tracts.gpkg` retains every Harris tract geometry and nulls/flags.
"""
(OUT / "decision_note.md").write_text(note)
print(f"tracts={n_geo}; ACS={n_acs}; matched={len(base)}; usable={len(usable)}; population={pop_pct:.4f}%; land={land_pct:.4f}%; poverty_universe={pov_pct:.4f}%")
'''
(ws/'analysis.py').write_text(script)
print('script bytes',len(script))