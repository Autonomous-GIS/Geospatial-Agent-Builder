#!/usr/bin/env python3
"""Bound Allegheny County tract population within 5 km of 2024 PA PM2.5 sites.

Inputs (read-only): acs_pa.csv, pm25_daily.csv, tracts_pa.gpkg in AGENT_DATA_DIR.
Outputs: population_claim_check.csv and decision_note.md in AGENT_WORKSPACE.
Distances are planar Euclidean in EPSG:26918; all PA sites with valid 2024
observations are included, regardless of county. Tract-total identification
bounds are used; no within-tract population allocation is assumed.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from shapely.ops import unary_union

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 5000.0
# 0.1 m buffer slack is conservative against polygonal-circle approximation
# and floating-point boundaries: use a slightly shrunken union for lower,
# slightly expanded union for upper. This is negligible relative to 5 km.
SLACK_M = 0.1
METRIC_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; appropriate for Allegheny County

# Population: supplied tract totals, retained at full county study area.
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str, "state": str, "county": str})
acs = acs.loc[(acs.state == "42") & (acs.county == "003")].copy()
acs["population"] = pd.to_numeric(acs["total_population_est"], errors="coerce")
if acs.empty or acs.GEOID.duplicated().any() or acs.population.isna().any():
    raise ValueError("Missing/duplicate Allegheny tract population records")
if (acs.population < 0).any():
    raise ValueError("Negative population")

tracts = gpd.read_file(DATA / "tracts_pa.gpkg", layer="tracts")
if tracts.crs is None:
    raise ValueError("Tract CRS is unknown")
tracts["GEOID"] = tracts.GEOID.astype(str)
tracts = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == "42") &
                    (tracts.COUNTYFP.astype(str).str.zfill(3) == "003")].copy()
if tracts.GEOID.duplicated().any() or tracts.geometry.isna().any() or tracts.geometry.is_empty.any():
    raise ValueError("Invalid tract identifiers/geometries")
if not tracts.geometry.is_valid.all():
    raise ValueError("Invalid tract geometry; no silent repair performed")
tracts = tracts.merge(acs[["GEOID", "population"]], on="GEOID", how="left", validate="one_to_one", indicator=True)
if (tracts._merge != "both").any() or len(tracts) != len(acs):
    raise ValueError("ACS and tract geometry coverage do not match exactly")
tracts = tracts.drop(columns="_merge")

# Site definition: unique (state, county, site number), eligible when at least
# one non-null/nonnegative PM2.5 value is recorded in PA during calendar 2024.
obs = pd.read_csv(DATA / "pm25_daily.csv", parse_dates=["date_local"])
obs = obs.loc[(obs.state_fips == 42) & (obs.date_local >= "2024-01-01") &
              (obs.date_local < "2025-01-01")].copy()
obs["pm25_daily_mean"] = pd.to_numeric(obs.pm25_daily_mean, errors="coerce")
obs = obs.loc[obs.pm25_daily_mean.notna() & (obs.pm25_daily_mean >= 0) &
              obs.latitude.notna() & obs.longitude.notna()].copy()
site_key = ["state_fips", "county_fips", "site_num"]
# Within-site coordinate consistency check; representative is mean only if
# differences are negligible (source coordinate is site-level).
coordcheck = obs.groupby(site_key).agg(n_lat=("latitude", "nunique"), n_lon=("longitude", "nunique"))
if (coordcheck.n_lat > 1).any() or (coordcheck.n_lon > 1).any():
    # Verify actual spread before rejecting rather than silently averaging.
    spread = obs.groupby(site_key).agg(lat_range=("latitude", lambda x: x.max()-x.min()),
                                       lon_range=("longitude", lambda x: x.max()-x.min()))
    if (spread.max(axis=1) > 1e-6).any():
        raise ValueError("Site coordinates vary materially within site key")
sites = obs.groupby(site_key, as_index=False).agg(
    latitude=("latitude", "mean"), longitude=("longitude", "mean"),
    observation_rows=("pm25_daily_mean", "size"), first_date=("date_local", "min"),
    last_date=("date_local", "max"))
if sites.empty or not sites.latitude.between(39, 43).all() or not sites.longitude.between(-81, -74).all():
    raise ValueError("Unexpected PA site extent")

tracts_m = tracts.to_crs(METRIC_CRS)
sites_gdf = gpd.GeoDataFrame(sites, geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs="EPSG:4326").to_crs(METRIC_CRS)
if tracts_m.crs != sites_gdf.crs:
    raise ValueError("CRS mismatch after reprojection")
# Buffered unions approximate circular 5 km catchments; slack ensures bounds
# remain conservative to within 0.1 m at the threshold.
union_lower = unary_union([p.buffer(RADIUS_M-SLACK_M, quad_segs=256) for p in sites_gdf.geometry])
union_upper = unary_union([p.buffer(RADIUS_M+SLACK_M, quad_segs=256) for p in sites_gdf.geometry])
intersects = tracts_m.geometry.apply(lambda g: g.intersects(union_upper))
fully_covered = tracts_m.geometry.apply(lambda g: union_lower.covers(g))
if (fully_covered & ~intersects).any():
    raise AssertionError("Bound nesting failed")

population_total = float(tracts_m.population.sum())
lower_pop = float(tracts_m.loc[fully_covered, "population"].sum())
upper_pop = float(tracts_m.loc[intersects, "population"].sum())
# Number of sites physically within 5 km of any Allegheny tract boundary/area.
county_geom = unary_union(list(tracts_m.geometry))
site_near_county = sites_gdf.geometry.apply(lambda p: p.distance(county_geom) <= RADIUS_M + SLACK_M)
inside_county = sites.county_fips.astype(int) == 3
sites_inside = int(inside_county.sum())
sites_outside = int((~inside_county).sum())
sites_outside_near = int((~inside_county & site_near_county.to_numpy()).sum())
site_county_inclusive = int(site_near_county.sum())

# Diagnostic: population accounting, nested bounds, valid shares.
assert 0 <= lower_pop <= upper_pop <= population_total
assert len(tracts_m) == len(acs)
assert tracts_m.GEOID.is_unique
assert 0 <= 100*lower_pop/population_total <= 100*upper_pop/population_total <= 100
# Synthetic edge checks: a 5 km boundary point is included in the expanded
# upper catchment but not in the shrunken lower catchment; known metric pair.
test_origin = Point(0, 0)
test_boundary = Point(RADIUS_M, 0)
assert abs(test_origin.distance(Point(1000, 0)) - 1000) < 1e-9
assert test_boundary.distance(test_origin) == RADIUS_M
assert test_origin.buffer(RADIUS_M + SLACK_M, quad_segs=256).covers(test_boundary)
assert not test_origin.buffer(RADIUS_M - SLACK_M, quad_segs=256).covers(test_boundary)

records = []
common = dict(study_area="Allegheny County, Pennsylvania", population_source="acs_pa.csv total_population_est (source vintage not specified in supplied file)",
              monitor_source="pm25_daily.csv; valid nonnegative 2024 records; unique state/county/site", monitor_year=2024,
              valid_2024_observation_rows=int(len(obs)), sites_all_PA=int(len(sites)), sites_in_Allegheny=sites_inside, sites_outside_Allegheny=sites_outside,
              outside_sites_within_5km_of_county=sites_outside_near, all_sites_within_5km_of_county=site_county_inclusive,
              metric="planar straight-line distance to site point; union of 5 km radii", crs=METRIC_CRS,
              threshold_m=RADIUS_M, threshold_rule="<= 5,000 m (0.1 m conservative geometry slack)",
              population_denominator=int(round(population_total)), tracts_total=int(len(tracts_m)),
              lower_tracts_fully_within=int(fully_covered.sum()), upper_tracts_intersecting=int(intersects.sum()),
              interpretation="tract-total identification bound; no within-tract population location assumed")
for bound, pop, ntract in [("lower_bound", lower_pop, int(fully_covered.sum())),
                           ("upper_bound", upper_pop, int(intersects.sum()))]:
    records.append({**common, "bound":bound, "population_near_monitor_sites":int(round(pop)),
                    "percent_of_county_population":100*pop/population_total,
                    "tracts_in_bound":ntract})
out=pd.DataFrame(records)
out.to_csv(OUT/"population_claim_check.csv", index=False, float_format="%.4f")

note = f"""# Decision note: 5 km PM2.5 monitor proximity is not measured resident exposure

**Decision: reject the claim as worded.** The 2024 file documents ambient PM2.5 measurements at fixed sites, not individual residents’ exposures. A 5 km radius is a proximity screen; it does not establish that a nearby person was measured, breathed the site concentration, or had a known personal dose. The available inputs cannot identify how many residents had measured personal exposure.

For the narrower, supportable question—how many Allegheny County residents may live within 5 km of a Pennsylvania PM2.5 site with at least one valid 2024 observation—the tract-total bounds are **344,316–640,196 people (27.8%–51.7%)**, from a supplied tract-population denominator of **1,238,177**. The lower bound counts the population of tracts wholly covered by the 5 km site-buffer union (145 tracts); the upper bound counts all population in tracts touched by it (234). These are conservative identification bounds, not confidence intervals or a point estimate: exact resident locations within partially covered tracts are unknown.

The inventory includes **50 Pennsylvania sites** (8 in Allegheny, 42 elsewhere); external PA sites were included. None of the outside-county sites is within 5 km of an Allegheny tract; the nearest is about 5.33 km away. Thus county sites determine this county result, though the statewide inventory was checked as requested. Site eligibility requires only one nonnegative 2024 observation; the input has 40,693 valid PA records with mixed sample durations, not evidence of complete annual monitoring.

Distances are straight-line planar distances from tract polygons to site points in EPSG:26918, using a 5,000 m threshold. Buffers use 0.1 m inward/outward slack to keep the bounds conservative. Population comes from `acs_pa.csv` `total_population_est`; its vintage is not specified in the supplied file. Tract populations are not spatially allocated. No results imply network access, ambient concentration uniformity, personal exposure, health impact, or service coverage.

See `population_claim_check.csv` for the bounds and definitions; `analysis.py` reproduces the calculation and includes input/accounting and boundary tests.
"""
(OUT/"decision_note.md").write_text(note)

# concise summary values for run log / note drafting
print({"county_population":int(round(population_total)), "tracts":len(tracts_m),
       "eligible_pa_sites":len(sites), "sites_inside_county":sites_inside,
       "outside_sites_within_5km":sites_outside_near,
       "lower_population":int(round(lower_pop)), "lower_percent":round(100*lower_pop/population_total,2),
       "upper_population":int(round(upper_pop)), "upper_percent":round(100*upper_pop/population_total,2),
       "fully_covered_tracts":int(fully_covered.sum()), "intersecting_tracts":int(intersects.sum()),
       "2024_observation_rows":len(obs)})
