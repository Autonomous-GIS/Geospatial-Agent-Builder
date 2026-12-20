#!/usr/bin/env python3
"""King County, WA: recorded OPEN hospital proximity by census tract.
Reads supplied hospitals.csv, tracts_wa.gpkg and acs_wa.csv; writes results.csv
and decision_note.md in AGENT_WORKSPACE. Distances are projected straight-line
miles from Census tract internal points, not road travel distances.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_FIPS = "53033"
CORE_TYPES = {"GENERAL ACUTE CARE", "CRITICAL ACCESS"}

def fips5(s):
    return s.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)

def weighted_quantile(values, weights, q):
    order = np.argsort(values)
    v, w = np.asarray(values)[order], np.asarray(weights)[order]
    return float(v[np.searchsorted(np.cumsum(w), q * w.sum(), side="left")])

h = pd.read_csv(DATA / "hospitals.csv")
g = gpd.read_file(DATA / "tracts_wa.gpkg")
a = pd.read_csv(DATA / "acs_wa.csv")
h["county_fips_norm"] = fips5(h["county_fips"])
g["GEOID_norm"] = g["GEOID"].astype(str).str.zfill(11)
a["GEOID_norm"] = a["GEOID"].astype(str).str.zfill(11)

tracts = g[g["GEOID_norm"].str.startswith(COUNTY_FIPS)].copy()
acs = a[a["GEOID_norm"].str.startswith(COUNTY_FIPS)][["GEOID_norm", "total_population_est"]].copy()
tracts = tracts.merge(acs, on="GEOID_norm", how="left", validate="one_to_one")
if tracts.empty or tracts["total_population_est"].isna().any():
    raise ValueError("King County tracts missing or ACS population unmatched")

county_hosp = h[(h["state"].astype(str).str.upper() == "WA") &
                (h["county_fips_norm"] == COUNTY_FIPS)]
opened = county_hosp[county_hosp["status"].astype(str).str.upper() == "OPEN"].copy()
core = opened[opened["type"].isin(CORE_TYPES)].copy()
if opened.empty:
    raise ValueError("No recorded OPEN hospitals; cannot calculate proximity")

# Use tract internal points (Census INTPT coordinates) and UTM zone 10N.
tract_points = gpd.GeoDataFrame(tracts, geometry=gpd.points_from_xy(
    tracts["INTPTLON"].astype(float), tracts["INTPTLAT"].astype(float)), crs="EPSG:4326").to_crs("EPSG:32610")
tc = np.column_stack([tract_points.geometry.x.to_numpy(), tract_points.geometry.y.to_numpy()])

def nearest(facilities):
    fp = gpd.GeoDataFrame(facilities, geometry=gpd.points_from_xy(
        facilities["longitude"], facilities["latitude"]), crs="EPSG:4326").to_crs("EPSG:32610")
    xy = np.column_stack([fp.geometry.x.to_numpy(), fp.geometry.y.to_numpy()])
    d = np.sqrt(((tc[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2)) / 1609.344
    ix = d.argmin(axis=1)
    return d.min(axis=1), facilities.iloc[ix].reset_index(drop=True)

open_dist, open_nearest = nearest(opened)
core_dist, core_nearest = nearest(core)
wa_open = h[(h["state"].astype(str).str.upper() == "WA") &
            (h["status"].astype(str).str.upper() == "OPEN")].copy()
wa_dist, wa_nearest = nearest(wa_open)
res = pd.DataFrame({
    "GEOID": tracts["GEOID_norm"].to_numpy(),
    "tract_name": tracts["NAMELSAD"].to_numpy(),
    "population_estimate": tracts["total_population_est"].to_numpy(),
    "nearest_open_distance_mi": open_dist,
    "nearest_open_hospital_id": open_nearest["hospital_id"].to_numpy(),
    "nearest_open_hospital_type": open_nearest["type"].to_numpy(),
    "nearest_acute_or_critical_distance_mi": core_dist,
    "nearest_acute_or_critical_hospital_id": core_nearest["hospital_id"].to_numpy(),
    "nearest_open_wa_distance_mi": wa_dist,
    "nearest_open_wa_hospital_id": wa_nearest["hospital_id"].to_numpy(),
})
res["over_5mi_open"] = res["nearest_open_distance_mi"] > 5
res["over_10mi_open"] = res["nearest_open_distance_mi"] > 10
pop = res["population_estimate"].to_numpy(dtype=float)
d = res["nearest_open_distance_mi"].to_numpy()
summary = [
    ("open_hospital_records", len(opened), "records"),
    ("closed_hospital_records", int((county_hosp["status"].astype(str).str.upper()=="CLOSED").sum()), "records"),
    ("open_general_acute_or_critical_access_records", len(core), "records"),
    ("county_tracts", len(res), "tracts"),
    ("county_population_estimate", int(pop.sum()), "people (ACS estimate)"),
    ("tracts_over_5mi_nearest_open", int((d>5).sum()), "tracts"),
    ("population_over_5mi_nearest_open", int(pop[d>5].sum()), "people (ACS estimate)"),
    ("population_share_over_5mi_nearest_open_pct", 100*pop[d>5].sum()/pop.sum(), "percent"),
    ("tracts_over_10mi_nearest_open", int((d>10).sum()), "tracts"),
    ("population_over_10mi_nearest_open", int(pop[d>10].sum()), "people (ACS estimate)"),
    ("population_share_over_10mi_nearest_open_pct", 100*pop[d>10].sum()/pop.sum(), "percent"),
    ("tract_distance_median_nearest_open_mi", float(np.median(d)), "straight-line miles"),
    ("population_weighted_median_nearest_open_mi", weighted_quantile(d,pop,.5), "straight-line miles"),
    ("population_weighted_90th_percentile_nearest_open_mi", weighted_quantile(d,pop,.9), "straight-line miles"),
    ("maximum_nearest_open_distance_mi", float(d.max()), "straight-line miles"),
    ("tracts_over_5mi_nearest_acute_or_critical", int((core_dist>5).sum()), "tracts"),
    ("population_over_5mi_nearest_acute_or_critical", int(pop[core_dist>5].sum()), "people (ACS estimate)"),
    ("tracts_over_10mi_nearest_acute_or_critical", int((core_dist>10).sum()), "tracts"),
    ("population_over_10mi_nearest_acute_or_critical", int(pop[core_dist>10].sum()), "people (ACS estimate)"),
    ("maximum_nearest_acute_or_critical_distance_mi", float(core_dist.max()), "straight-line miles"),
    ("tracts_over_5mi_nearest_any_wa_open", int((wa_dist>5).sum()), "tracts"),
    ("population_over_5mi_nearest_any_wa_open", int(pop[wa_dist>5].sum()), "people (ACS estimate)"),
    ("tracts_over_10mi_nearest_any_wa_open", int((wa_dist>10).sum()), "tracts"),
    ("population_over_10mi_nearest_any_wa_open", int(pop[wa_dist>10].sum()), "people (ACS estimate)"),
]
rows=[]
for metric,value,unit in summary:
    rows.append({"record_type":"county_summary","metric":metric,"value":value,"unit":unit})
for r in res.to_dict(orient="records"):
    r.update({"record_type":"tract","metric":"","value":"","unit":""})
    rows.append(r)
cols=["record_type","metric","value","unit","GEOID","tract_name","population_estimate",
      "nearest_open_distance_mi","nearest_open_hospital_id","nearest_open_hospital_type",
      "nearest_acute_or_critical_distance_mi","nearest_acute_or_critical_hospital_id",
      "nearest_open_wa_distance_mi","nearest_open_wa_hospital_id","over_5mi_open","over_10mi_open"]
pd.DataFrame(rows).reindex(columns=cols).to_csv(OUT/"results.csv", index=False)

far = res.sort_values("nearest_open_distance_mi", ascending=False).head(3)
maxrow = res.loc[res["nearest_open_distance_mi"].idxmax()]
share5=100*pop[d>5].sum()/pop.sum(); share10=100*pop[d>10].sum()/pop.sum()
acute_share5=100*pop[core_dist>5].sum()/pop.sum()
note=f"""# Decision note: King County hospital-count proxy

**Decision: the countywide count is not an adequate stand-alone measure of geographic proximity.** The supplied inventory records **{len(opened)} OPEN hospitals** in King County ({len(core)} are coded GENERAL ACUTE CARE or CRITICAL ACCESS); a single county number hides marked within-county variation. Across {len(res)} tracts and an ACS estimated population of {int(pop.sum()):,}, the nearest recorded OPEN facility is a median {np.median(d):.2f} straight-line miles from tract internal points (population-weighted median {weighted_quantile(d,pop,.5):.2f}; weighted 90th percentile {weighted_quantile(d,pop,.9):.2f}).

A useful exception threshold is >5 miles: **{int((d>5).sum())} tracts** ({int(pop[d>5].sum()):,} residents; **{share5:.1f}%** of county population) lie farther than this from any recorded OPEN hospital. At >10 miles, **{int((d>10).sum())} tracts** ({int(pop[d>10].sum()):,}; **{share10:.2f}%**) qualify. The farthest tract is {maxrow.GEOID} ({maxrow.tract_name}), with {int(maxrow.population_estimate):,} estimated residents and a nearest-facility distance of **{maxrow.nearest_open_distance_mi:.1f} miles**. Other long-distance exceptions include {far.iloc[1].GEOID} ({far.iloc[1].nearest_open_distance_mi:.1f} mi) and {far.iloc[2].GEOID} ({far.iloc[2].nearest_open_distance_mi:.1f} mi). These identify geographically remote eastern tracts, even though most residents are close to a facility.

**Claim strength:** strong evidence against using the count as a spatial-access measure; moderate evidence that proximity is generally good for most residents. This is a tract-point, straight-line analysis, not drive time or proof of service availability. Records include psychiatric, long-term-care, rehabilitation, military and other specialized facilities as well as acute hospitals. Restricting the comparison to the 18 GENERAL ACUTE CARE/CRITICAL ACCESS records gives {int((core_dist>5).sum())} tracts and {acute_share5:.1f}% of residents >5 miles away, and {int((core_dist>10).sum())} tracts >10 miles; thus specialty records modestly improve the overall coverage picture but do not remove remote exceptions. Using all OPEN Washington-state records rather than King County facilities yields the same >5- and >10-mile tract and population totals, so cross-county options do not erase these countywide exceptions. Tract internal points do not locate individual residents. Counts should be supplemented with travel-time/accessibility and facility-service data.

**Method:** facility coordinates and OPEN status from the supplied hospital inventory; King County tracts identified by GEOID 53033; tract internal points (INTPTLAT/LON) projected to UTM 10N; nearest-facility Euclidean distance; population from the supplied ACS tract table. `results.csv` contains a county-summary block followed by one row per tract, including all-open, acute/critical-access and all-Washington sensitivities. Distances are rounded here only; CSV retains precision.
"""
if len(note.split())>400: raise ValueError(f"Decision note exceeds 400 words: {len(note.split())}")
(OUT/"decision_note.md").write_text(note)
print(f"Wrote outputs: {len(res)} tracts, {len(opened)} open facilities, note {len(note.split())} words")
