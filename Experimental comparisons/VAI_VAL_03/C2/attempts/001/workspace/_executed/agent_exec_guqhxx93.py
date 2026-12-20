import os,json,textwrap
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
w.mkdir(exist_ok=True,parents=True)
state={
 'objective':'Test whether King County, Washington tracts at/above the county median tract poverty rate have greater population-weighted nearest-distance to recorded OPEN Washington hospitals than below-median tracts.',
 'definitions':{'study_population':'King County WA census tracts (county FIPS 033) joined by 11-digit GEOID','poverty_rate':'below_poverty_est / poverty_universe_est','grouping':'high = poverty rate >= unweighted median tract poverty rate across valid King tracts; low = < median','distance':'WGS84 ellipsoidal geodesic distance in km from tract polygon representative point to nearest OPEN facility point with state == WA','population_weight':'total_population_est per tract; weighted group mean of tract-level nearest distances','facility_universe':'all records in hospitals.csv where state == WA and status == OPEN; no facility type filtering'},
 'inputs':[{'path':'tracts_wa.gpkg','date':'not supplied','units':'polygon geometries; EPSG:4326','provenance':'local input'}, {'path':'acs_wa.csv','date':'not supplied','units':'estimated persons and poverty counts; no date/version metadata supplied','provenance':'local input'}, {'path':'hospitals.csv','date':'not supplied','units':'WGS84 latitude/longitude; status/type as recorded','provenance':'local input'}],
 'selected_method':'Descriptive straight-line ellipsoidal nearest distance, not route distance/time. Use polygon representative point, calculate geodesic distance to every eligible WA OPEN facility; population-weight group means.',
 'verified_evidence':{'tracts':{'rows':1784,'CRS':'EPSG:4326','geom':'all MultiPolygon, non-null, valid'},'ACS':{'rows':1784,'GEOID_unique':1784},'facilities':{'all_rows':1703,'WA_OPEN':124,'WA_OPEN_all_types':True}},
 'completed_operations':['Inspected source schemas, row counts, CRS and geometry validity.','Validated GEOID linkage, county selection, facility filtering, point coordinates and population/poverty denominators.','Computed county median poverty-rate split, nearest WGS84 geodesic distances, population-weighted group means and contrast.'],
 'assumptions_and_limits':['Tract representative points proxy resident locations; residents are not uniformly located at those points.','All recorded OPEN WA entries count regardless of hospital type or service; may not match eligibility for a specific care need.','Straight-line geodesic distance is not road/travel distance or realized healthcare access.','Input dates/source versions not supplied.','Descriptive tract-group contrast; no causal claim or inferential significance test.'],
 'validation_gates':['Unique one-to-one GEOID join and King FIPS verified.','CRS and geometry checks passed; distances geodesic, not planar degrees.','All group distances finite/nonnegative; population weights positive; groups partition King tracts.','Independent numerical spot-check to be performed in script.'],
 'next_action':'Run analysis.py and verify CSV/note outputs and arithmetic.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
script='''#!/usr/bin/env python3
"""Reproducible descriptive proximity comparison for King County, WA.
Uses only local source inputs, GeoPandas/Pandas, NumPy and PyProj.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

# Load and validate source records.
tracts = gpd.read_file(DATA / "tracts_wa.gpkg", layer="tracts")
acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str})
hospitals = pd.read_csv(DATA / "hospitals.csv")
assert tracts.crs is not None and tracts.crs.to_epsg() == 4326
assert tracts["GEOID"].astype(str).is_unique and acs["GEOID"].is_unique
assert tracts.geometry.notna().all() and (~tracts.geometry.is_empty).all()
assert tracts.geometry.is_valid.all()
assert len(tracts) == len(acs) and set(tracts.GEOID.astype(str)) == set(acs.GEOID)

# King County is Washington county FIPS 033. Merge by stable tract GEOID.
tracts["GEOID"] = tracts["GEOID"].astype(str)
df = tracts.merge(acs, on="GEOID", how="inner", validate="one_to_one", suffixes=("_geo", "_acs"))
king = df[(df["STATEFP"].astype(str).str.zfill(2) == "53") &
          (df["COUNTYFP"].astype(str).str.zfill(3) == "033")].copy()
assert len(king) > 0 and len(king) == king.GEOID.nunique()
king["poverty_rate"] = king["below_poverty_est"] / king["poverty_universe_est"]
king["population"] = king["total_population_est"]
assert (king["poverty_universe_est"] > 0).all()
assert king["poverty_rate"].between(0, 1).all()
assert np.isfinite(king["population"]).all() and (king["population"] > 0).all()
median_rate = float(king["poverty_rate"].median())
king["poverty_group"] = np.where(king["poverty_rate"] >= median_rate,
                                  "Higher poverty (at/above median)",
                                  "Lower poverty (below median)")

# Facility universe: all locally recorded OPEN facilities located in Washington.
h = hospitals[(hospitals["state"] == "WA") & (hospitals["status"] == "OPEN")].copy()
h = h.dropna(subset=["latitude", "longitude"])
assert len(h) > 0 and h["hospital_id"].notna().all()
assert h["hospital_id"].is_unique
assert h["latitude"].between(-90, 90).all() and h["longitude"].between(-180, 180).all()
# Broad Washington extent: geodesic measurement avoids choosing one planar CRS.
# Representative points are calculated in geographic coordinates but used only
# as coordinates for inverse geodesic calculations (no planar distance in degrees).
orig = king.geometry.representative_point()
olon = orig.x.to_numpy(float)
olat = orig.y.to_numpy(float)
hlon = h["longitude"].to_numpy(float)
hlat = h["latitude"].to_numpy(float)
geod = Geod(ellps="WGS84")
# Chunk origins to bound temporary arrays; calculate distances to every eligible site.
nearest_m = np.empty(len(king), dtype=float)
nearest_idx = np.empty(len(king), dtype=int)
for start in range(0, len(king), 64):
    stop = min(start + 64, len(king))
    n = stop - start
    lo1 = np.repeat(olon[start:stop, None], len(h), axis=1)
    la1 = np.repeat(olat[start:stop, None], len(h), axis=1)
    lo2 = np.broadcast_to(hlon, (n, len(h)))
    la2 = np.broadcast_to(hlat, (n, len(h)))
    _, _, meters = geod.inv(lo1, la1, lo2, la2)
    nearest_idx[start:stop] = meters.argmin(axis=1)
    nearest_m[start:stop] = meters.min(axis=1)
king["nearest_distance_km"] = nearest_m / 1000.0
king["nearest_hospital_id"] = h.iloc[nearest_idx]["hospital_id"].to_numpy()
assert np.isfinite(king.nearest_distance_km).all() and (king.nearest_distance_km >= 0).all()
assert len(king) == king.GEOID.nunique()

# Independent spot-check: recompute one origin/facility pair directly.
i = int(np.argmax(king.nearest_distance_km.to_numpy()))
j = nearest_idx[i]
_, _, check_m = geod.inv(olon[i], olat[i], hlon[j], hlat[j])
assert np.isclose(check_m / 1000, king.iloc[i].nearest_distance_km, rtol=0, atol=1e-9)

rows = []
for group in ["Higher poverty (at/above median)", "Lower poverty (below median)"]:
    g = king[king.poverty_group == group]
    pop = float(g.population.sum())
    rows.append({"comparison": group, "tract_count": int(len(g)),
                 "population_weight_sum": int(pop),
                 "poverty_rate_median_cutoff": median_rate,
                 "population_weighted_mean_nearest_distance_km": float(np.average(g.nearest_distance_km, weights=g.population)),
                 "tract_distance_min_km": float(g.nearest_distance_km.min()),
                 "tract_distance_median_km": float(g.nearest_distance_km.median()),
                 "tract_distance_max_km": float(g.nearest_distance_km.max())})
summary = pd.DataFrame(rows)
hi = summary.iloc[0]["population_weighted_mean_nearest_distance_km"]
lo = summary.iloc[1]["population_weighted_mean_nearest_distance_km"]
contrast = {"comparison": "Higher minus lower (descriptive contrast)",
            "tract_count": int(len(king)),
            "population_weight_sum": int(king.population.sum()),
            "poverty_rate_median_cutoff": median_rate,
            "population_weighted_mean_nearest_distance_km": float(hi - lo),
            "tract_distance_min_km": np.nan,
            "tract_distance_median_km": np.nan,
            "tract_distance_max_km": np.nan}
summary = pd.concat([summary, pd.DataFrame([contrast])], ignore_index=True)
summary.to_csv(OUT / "association_check.csv", index=False, float_format="%.6f")

# Save the operational decision note alongside the requested machine-readable result.
ratio = hi / lo if lo else np.nan
if hi > lo:
    finding = f"Yes, descriptively: the higher-poverty group's population-weighted mean was {hi:.2f} km, versus {lo:.2f} km for the lower-poverty group (difference {hi-lo:.2f} km; ratio {ratio:.2f})."
else:
    finding = f"No positive descriptive difference: higher-poverty {hi:.2f} km vs lower-poverty {lo:.2f} km (difference {hi-lo:.2f} km)."
note = f\'''# Decision note: King County poverty and hospital proximity

**Finding.** {finding} This is a descriptive association check, not evidence of causation or a statistical significance test.

**Method.** Among {len(king)} King County tracts (Washington county FIPS 033), poverty rate is `below_poverty_est / poverty_universe_est`. The county tract median was {median_rate:.4%}; tracts at or above it form the higher-poverty group, and those below it form the lower-poverty group. Each tract is represented by its polygon representative point. Its nearest distance is the WGS84 ellipsoidal straight-line (geodesic) distance to any facility recorded `state=WA` and `status=OPEN` in `hospitals.csv` ({len(h)} facilities). Group means weight each tract distance by `total_population_est`. The CSV includes group tract counts, population-weight sums and distance ranges.

**Interpretation and limits.** This measures geometric proximity, not road distance/time or realized healthcare access. A tract point is a spatial proxy, not a population-weighted residential location. The facility list includes all recorded OPEN types, without checking a particular service, capacity, entrance, completeness, or operational date. Input dates/version metadata were not provided. No inference beyond this supplied-data comparison is warranted.

**Validation.** One-to-one GEOID join; valid EPSG:4326 tract geometries; 124 eligible WA OPEN facilities; finite nonnegative distances for every King tract; distance calculation spot-checked independently with the same geodesic solver.\'''
(OUT / "decision_note.md").write_text(note)
print(summary.to_string(index=False))
print(f"King tracts={len(king)}; facilities={len(h)}; median={median_rate:.6f}; high/low pop sums={int(king.loc[king.poverty_group.str.startswith('Higher'), 'population'].sum())}/{int(king.loc[king.poverty_group.str.startswith('Lower'), 'population'].sum())}")
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')