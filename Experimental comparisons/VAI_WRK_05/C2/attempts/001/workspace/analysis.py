#!/usr/bin/env python3
"""Compare clipped road-centerline stock and tract-origin proximity to recorded OPEN hospitals.
Run: python analysis.py [input_dir] [output_dir]
Distances are straight-line WGS84 geodesics from Census tract internal points; not travel times.
"""
from pathlib import Path
import sys, json
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree
from pyproj import Geod

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'input'
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)
TARGET = {'53033':'King','53053':'Pierce'}

# Census polygons and local metric CRS (UTM 10N) for areas and lengths.
counties = gpd.read_file(ROOT/'counties.geojson')
counties = counties[counties.GEOID.astype(str).isin(TARGET)].copy().to_crs('EPSG:32610')
counties['GEOID'] = counties.GEOID.astype(str)
if set(counties.GEOID) != set(TARGET):
    raise ValueError('Expected King and Pierce county polygons')
polys = {r.GEOID:r.geometry for _,r in counties.iterrows()}
# CENSUSAREA is Census land area in square miles; use land area rather than
# polygon area including water for road-density denominators.
county_area = counties.set_index('GEOID')['CENSUSAREA'].astype(float)
area_km2 = {k:float(county_area.loc[k])*2.589988110336 for k in TARGET}

# Deduplicate exact repeated TIGER-like centerline records (LINEARID duplicates are
# exact geometry copies representing county attribution, verified by geometry WKB).
roads = gpd.read_file(ROOT/'roads_wa.gpkg').to_crs('EPSG:32610')
if roads.LINEARID.duplicated().any():
    # Keep one identical geometry for each identifier. Fail rather than silently
    # discarding non-identical records sharing an identifier.
    dup = roads[roads.LINEARID.duplicated(False)]
    if not dup.groupby('LINEARID').geometry.apply(lambda s: len({g.wkb for g in s}) == 1).all():
        raise ValueError('Non-identical road geometries share LINEARID')
    roads = roads.drop_duplicates('LINEARID').copy()
# Spatially limit costly overlays to features meeting either target county.
union = polys['53033'].union(polys['53053'])
idx = roads.sindex.query(union, predicate='intersects')
candidates = roads.iloc[np.unique(idx)].copy()
road_km = {}
for geoid, poly in polys.items():
    clipped = candidates.geometry.intersection(poly)
    road_km[geoid] = float(clipped.length.sum()/1000)
# A centerline lying exactly on the common county boundary is assigned once to
# King (deterministic tie-break), not double counted in both territorial stocks.
shared = polys['53033'].boundary.intersection(polys['53053'].boundary)
if not shared.is_empty:
    bi = candidates.sindex.query(shared, predicate='intersects')
    border_m = candidates.iloc[np.unique(bi)].geometry.intersection(shared).length.sum()
    road_km['53053'] -= float(border_m/1000)

# Population inputs: tract estimates as provided; separate 2024 county denominator
# is retained for comparable county road-per-capita rates (vintage mismatch noted).
acs = pd.read_csv(ROOT/'acs_wa.csv', dtype={'GEOID':str})
acs['GEOID'] = acs.GEOID.str.zfill(11)
acs = acs[acs.GEOID.str[:5].isin(TARGET)].copy()
if acs.GEOID.duplicated().any():
    raise ValueError('Duplicate ACS tract GEOID')
tracts = gpd.read_file(ROOT/'tracts_wa.gpkg')
tracts['GEOID'] = tracts.GEOID.astype(str).str.zfill(11)
tracts = tracts[tracts.GEOID.str[:5].isin(TARGET)].copy()
tracts = tracts.merge(acs[['GEOID','total_population_est']], on='GEOID', how='left', validate='one_to_one')
if tracts.total_population_est.isna().any():
    raise ValueError('Missing ACS population for a target tract')
tracts['county_geoid'] = tracts.GEOID.str[:5]
# Census INTPTLAT/LON are representative internal points, not population-weighted centroids.
lat = pd.to_numeric(tracts.INTPTLAT)
lon = pd.to_numeric(tracts.INTPTLON)

# All recorded OPEN locations are considered, including outside county boundaries.
# Inventory is not statewide-complete in this input; see decision note.
hosp = pd.read_csv(ROOT/'hospitals.csv')
hosp = hosp[hosp.status.astype(str).str.upper().eq('OPEN')].copy()
hosp = hosp.dropna(subset=['latitude','longitude'])
hosp['latitude'] = pd.to_numeric(hosp.latitude)
hosp['longitude'] = pd.to_numeric(hosp.longitude)
hosp = hosp[hosp.latitude.between(-90,90) & hosp.longitude.between(-180,180)].reset_index(drop=True)
if hosp.empty:
    raise ValueError('No valid recorded OPEN hospital points')
# Unit-sphere nearest neighbor guarantees correct nearest ordering globally; then
# calculate final distance as WGS84 ellipsoidal geodesic.
def xyz(latv, lonv):
    la, lo = np.radians(latv), np.radians(lonv)
    return np.column_stack((np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)))
tree = cKDTree(xyz(hosp.latitude.to_numpy(), hosp.longitude.to_numpy()))
_, nn = tree.query(xyz(lat.to_numpy(), lon.to_numpy()), k=1)
near = hosp.iloc[nn].reset_index(drop=True)
geod = Geod(ellps='WGS84')
_, _, meters = geod.inv(lon.to_numpy(), lat.to_numpy(), near.longitude.to_numpy(), near.latitude.to_numpy())
tracts['nearest_open_hospital_km'] = np.asarray(meters)/1000
tracts['nearest_hospital_id'] = near.hospital_id.astype(str).to_numpy()
tracts['nearest_hospital_name'] = near.name.fillna('').astype(str).to_numpy()
tracts['nearest_hospital_county'] = near.county.fillna('').astype(str).to_numpy()
tracts['nearest_hospital_state'] = near.state.fillna('').astype(str).to_numpy()

# County populations from the explicitly 2024 county input.
cp = pd.read_csv(ROOT/'county_population.csv', dtype={'GEOID':str})
cp['GEOID'] = cp.GEOID.str.zfill(5)
cp = cp[cp.GEOID.isin(TARGET)].set_index('GEOID')
if set(cp.index) != set(TARGET):
    raise ValueError('Missing county population input')
# Weighted quantile; zero-population tracts remain in unweighted tract distribution.
def wquantile(x, w, q):
    x, w = np.asarray(x,float), np.asarray(w,float)
    ok = np.isfinite(x) & np.isfinite(w) & (w>0)
    if not ok.any(): return np.nan
    ix=np.argsort(x[ok]); xx=x[ok][ix]; ww=w[ok][ix]
    return float(xx[np.searchsorted(np.cumsum(ww), q*ww.sum(), side='left').clip(max=len(xx)-1)])

records=[]
for geoid, name in TARGET.items():
    t=tracts[tracts.county_geoid.eq(geoid)].copy()
    pop=t.total_population_est.astype(float).to_numpy()
    d=t.nearest_open_hospital_km.to_numpy()
    acs_pop=float(pop.sum())
    stats={
        'tract_count':len(t), 'tract_population_sum_est':acs_pop,
        'tract_distance_mean_unweighted_km':float(np.mean(d)),
        'tract_distance_median_unweighted_km':float(np.median(d)),
        'tract_distance_p90_unweighted_km':float(np.quantile(d,.9)),
        'tract_distance_max_km':float(np.max(d)),
        'tract_distance_mean_pop_weighted_km':float(np.average(d,weights=pop)) if pop.sum()>0 else np.nan,
        'tract_distance_median_pop_weighted_km':wquantile(d,pop,.5),
        'population_share_in_tracts_origin_within_10km_recorded_open':float(pop[d<=10].sum()/pop.sum()) if pop.sum()>0 else np.nan,
        'population_share_in_tracts_origin_within_25km_recorded_open':float(pop[d<=25].sum()/pop.sum()) if pop.sum()>0 else np.nan,
        'tract_distance_iqr_km':float(np.quantile(d,.75)-np.quantile(d,.25)),
    }
    county_poly=polys[geoid]
    h_in = hosp[(hosp.state.astype(str).eq('WA')) & (hosp.county.astype(str).str.casefold().eq(name.casefold()))]
    # County-level road indicators and tract-distribution summaries, not a combined score.
    row={'record_type':'county','geoid':geoid,'name':name,'population_2024':int(cp.loc[geoid,'population_2024']),
         'area_km2':area_km2[geoid], 'clipped_road_centerline_km':road_km[geoid],
         'road_km_per_km2':road_km[geoid]/area_km2[geoid],
         'road_km_per_1000_population_2024':road_km[geoid]/int(cp.loc[geoid,'population_2024'])*1000,
         'recorded_open_hospitals_in_county':len(h_in), **stats}
    records.append(row)

# Tidy combined CSV: one county summary row per county plus one tract row per tract.
base_cols=['record_type','geoid','name','population_2024','area_km2','clipped_road_centerline_km','road_km_per_km2','road_km_per_1000_population_2024','recorded_open_hospitals_in_county',
           'tract_count','tract_population_sum_est','tract_distance_mean_unweighted_km','tract_distance_median_unweighted_km','tract_distance_p90_unweighted_km','tract_distance_max_km','tract_distance_mean_pop_weighted_km','tract_distance_median_pop_weighted_km','population_share_in_tracts_origin_within_10km_recorded_open','population_share_in_tracts_origin_within_25km_recorded_open','tract_distance_iqr_km',
           'nearest_open_hospital_km','nearest_hospital_id','nearest_hospital_name','nearest_hospital_county','nearest_hospital_state']
for _,r in tracts.iterrows():
    records.append({'record_type':'tract','geoid':r.GEOID,'name':r.NAMELSAD,'population_2024':np.nan,
                    'tract_population_sum_est':float(r.total_population_est),
                    'nearest_open_hospital_km':float(r.nearest_open_hospital_km),
                    'nearest_hospital_id':r.nearest_hospital_id,'nearest_hospital_name':r.nearest_hospital_name,
                    'nearest_hospital_county':r.nearest_hospital_county,'nearest_hospital_state':r.nearest_hospital_state})
result=pd.DataFrame(records).reindex(columns=base_cols)
result.to_csv(OUT/'results.csv',index=False,float_format='%.6f')

# Provenance/quality summary needed for reproducibility and decision-note validation.
qc={
 'target_counties':TARGET,'roads_input_rows':int(len(gpd.read_file(ROOT/'roads_wa.gpkg'))),
 'unique_road_ids_after_exact_dedup':int(roads.LINEARID.nunique()),'target_candidate_roads':int(len(candidates)),
 'shared_boundary_road_km_assigned_to_king':float(border_m/1000) if not shared.is_empty else 0.0,
 'tract_counts':{k:int((tracts.county_geoid==k).sum()) for k in TARGET},
 'hospital_open_valid_points_used':int(len(hosp)),'hospital_states_in_input':sorted(pd.read_csv(ROOT/'hospitals.csv').state.dropna().unique().tolist()),
 'nearest_hospital_states_for_target_tracts':sorted(tracts.nearest_hospital_state.unique().tolist()),
 'tract_pop_sums':{k:float(tracts.loc[tracts.county_geoid.eq(k),'total_population_est'].sum()) for k in TARGET},
 'county_population_2024':{k:int(cp.loc[k,'population_2024']) for k in TARGET},
 'results_rows':int(len(result)),'crs_metric':'EPSG:32610','distance_method':'WGS84 ellipsoidal geodesic from Census INTPT point; straight-line'}
(OUT/'analysis_qc.json').write_text(json.dumps(qc,indent=2))
print(json.dumps(qc,indent=2))
print(result[result.record_type.eq('county')].to_string(index=False))
