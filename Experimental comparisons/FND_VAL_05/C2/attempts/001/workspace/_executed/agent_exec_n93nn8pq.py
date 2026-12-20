import os, pathlib, textwrap
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Compare King County's recorded OPEN hospital count with tract-centroid proximity.

Inputs (read-only): hospitals.csv, tracts_wa.gpkg, acs_wa.csv in AGENT_DATA_DIR.
Outputs: results.csv, decision_note.md, skill_task_state.json in AGENT_WORKSPACE.
Distances are projected straight-line geometry (EPSG:32610), not route time/access.
"""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
CRS_METRIC = 'EPSG:32610'  # UTM zone 10N, appropriate for King County
TARGET_GEOID = '53033'

hosp = pd.read_csv(DATA/'hospitals.csv', low_memory=False)
tracts = gpd.read_file(DATA/'tracts_wa.gpkg')
acs = pd.read_csv(DATA/'acs_wa.csv', dtype={'GEOID':str})
# Normalize census codes and retain only target county tracts.
tracts['GEOID'] = tracts['GEOID'].astype(str).str.zfill(11)
tracts['COUNTYFP'] = tracts['COUNTYFP'].astype(str).str.zfill(3)
tracts = tracts[(tracts['STATEFP'].astype(str).str.zfill(2)=='53') &
                (tracts['COUNTYFP']=='033')].copy()
acs['GEOID'] = acs['GEOID'].astype(str).str.zfill(11)
acs['total_population_est'] = pd.to_numeric(acs['total_population_est'], errors='coerce')
acs = acs[['GEOID','total_population_est']]
assert len(tracts)==495 and not tracts.GEOID.duplicated().any()
assert not acs.GEOID.duplicated().any()
tracts = tracts.merge(acs, on='GEOID', how='left', validate='one_to_one')
assert tracts.total_population_est.notna().all() and (tracts.total_population_est>=0).all()

# One county count per recorded open hospital row; confirm IDs are unique in target.
open_all = hosp[(hosp['status'].astype(str).str.upper()=='OPEN')].copy()
wa_open = open_all[open_all['state'].astype(str).str.upper()=='WA'].copy()
king_open = wa_open[pd.to_numeric(wa_open['county_fips'], errors='coerce')==53033].copy()
assert len(king_open)==king_open.hospital_id.nunique()==29
assert len(wa_open)==wa_open.hospital_id.nunique()==124
# Use all eligible WA locations to avoid treating county boundaries as barriers.
wa_open['latitude'] = pd.to_numeric(wa_open.latitude, errors='coerce')
wa_open['longitude'] = pd.to_numeric(wa_open.longitude, errors='coerce')
assert wa_open[['latitude','longitude']].notna().all().all()
wa_points = gpd.GeoDataFrame(wa_open, geometry=gpd.points_from_xy(wa_open.longitude,wa_open.latitude), crs='EPSG:4326').to_crs(CRS_METRIC)
king_points = wa_points[pd.to_numeric(wa_points.county_fips,errors='coerce')==53033].copy()

# Polygon centroid is an explicit, reproducible tract origin proxy; also test
# point-on-surface as a sensitivity origin. Neither is a population-weighted origin.
tm = tracts.to_crs(CRS_METRIC).reset_index(drop=True)
cent = tm.geometry.centroid
inside = tm.geometry.representative_point()

def nearest(origin, destinations):
    xy = np.column_stack([destinations.geometry.x.to_numpy(), destinations.geometry.y.to_numpy()])
    q = np.column_stack([origin.x.to_numpy(), origin.y.to_numpy()])
    dist, ix = cKDTree(xy).query(q, k=1)
    return dist, ix

d_all, i_all = nearest(cent, wa_points)
d_king, i_king = nearest(cent, king_points)
d_inside, i_inside = nearest(inside, wa_points)
near_all = wa_points.iloc[i_all].reset_index(drop=True)
near_king = king_points.iloc[i_king].reset_index(drop=True)
out = pd.DataFrame({
    'GEOID':tm.GEOID.astype(str), 'tract_name':tm['NAMELSAD'].astype(str),
    'population_est':tm.total_population_est.astype(float),
    'nearest_open_wa_hospital_id':near_all.hospital_id.astype(str).to_numpy(),
    'nearest_open_wa_hospital_county':near_all.county.astype(str).to_numpy(),
    'nearest_open_wa_distance_km':d_all/1000,
    'nearest_open_wa_distance_mi':d_all/1609.344,
    'nearest_is_outside_king_county':(pd.to_numeric(near_all.county_fips,errors='coerce').to_numpy()!=53033),
    'nearest_king_only_hospital_id':near_king.hospital_id.astype(str).to_numpy(),
    'nearest_king_only_distance_km':d_king/1000,
    'nearest_king_only_distance_mi':d_king/1609.344,
    'king_only_distance_penalty_km':(d_king-d_all)/1000,
    'point_on_surface_nearest_wa_distance_km':d_inside/1000,
})
out['tract_centroid_over_10km'] = out.nearest_open_wa_distance_km >= 10
out['tract_centroid_over_20km'] = out.nearest_open_wa_distance_km >= 20
out['recorded_open_king_count'] = len(king_open)
out.to_csv(OUT/'results.csv',index=False,float_format='%.4f')

# Weighted empirical quantiles; population totals are tract attributes, not
# residents individually located at centroids.
def wquantile(x,w,q):
    x=np.asarray(x,float); w=np.asarray(w,float); ok=np.isfinite(x)&np.isfinite(w)&(w>=0)
    x=x[ok]; w=w[ok]
    if w.sum()==0: return float('nan')
    ix=np.argsort(x); x=x[ix]; w=w[ix]
    return float(x[np.searchsorted(np.cumsum(w),q*w.sum(),side='left')])

def summary(arr, weights=None):
    arr=np.asarray(arr,float)
    if weights is None:
        return {f'p{p}':float(np.percentile(arr,p)) for p in (50,75,90,95,100)}
    return {f'p{p}':wquantile(arr,weights,p/100) for p in (50,75,90,95,100)}

pop=out.population_est.to_numpy(); dist=out.nearest_open_wa_distance_km.to_numpy()
count_over10=int((dist>=10).sum()); count_over20=int((dist>=20).sum())
pop_over10=float(pop[dist>=10].sum()); pop_over20=float(pop[dist>=20].sum())
county_nearest_share=float(out.nearest_is_outside_king_county.mean())
penalty=out.king_only_distance_penalty_km.to_numpy()
maxrow=out.iloc[int(np.argmax(dist))]
# Sensitivity classification comparison, alternate point on surface vs centroid.
cent10=dist>=10; surf10=out.point_on_surface_nearest_wa_distance_km.to_numpy()>=10
cent20=dist>=20; surf20=out.point_on_surface_nearest_wa_distance_km.to_numpy()>=20
metrics={
 'county_open_hospital_rows':int(len(king_open)), 'county_open_hospital_unique_ids':int(king_open.hospital_id.nunique()),
 'state_open_hospital_rows':int(len(wa_open)), 'tracts':int(len(out)), 'population_sum_est':float(pop.sum()),
 'centroid_distance_km':summary(dist),
 'population_weighted_centroid_distance_km':summary(dist,pop),
 'tracts_centroid_ge_10km':count_over10,'tract_share_ge_10km':count_over10/len(out),
 'population_in_tracts_centroid_ge_10km_est':pop_over10,'population_share_in_tracts_centroid_ge_10km_est':pop_over10/pop.sum(),
 'tracts_centroid_ge_20km':count_over20,'tract_share_ge_20km':count_over20/len(out),
 'population_in_tracts_centroid_ge_20km_est':pop_over20,'population_share_in_tracts_centroid_ge_20km_est':pop_over20/pop.sum(),
 'nearest_provider_outside_king_tracts':int(out.nearest_is_outside_king_county.sum()),
 'nearest_provider_outside_king_share':county_nearest_share,
 'king_only_distance_penalty_km':summary(penalty),
 'king_only_penalty_ge_5km_tracts':int((penalty>=5).sum()),
 'point_on_surface_ge_10km_tracts':int(surf10.sum()),'centroid_vs_surface_10km_discordant_tracts':int((cent10!=surf10).sum()),
 'point_on_surface_ge_20km_tracts':int(surf20.sum()),'centroid_vs_surface_20km_discordant_tracts':int((cent20!=surf20).sum()),
 'farthest_tract_geoid':str(maxrow.GEOID),'farthest_tract_name':str(maxrow.tract_name),
 'farthest_distance_km':float(maxrow.nearest_open_wa_distance_km),'farthest_nearest_provider_county':str(maxrow.nearest_open_wa_hospital_county),
}

note=f'''# King County hospital proximity: decision note

## Finding
**A countywide count is not an adequate representation of geographic proximity.** The source records {len(king_open)} unique recorded OPEN hospitals assigned to King County. That is a county inventory count, not an access statistic. For {len(out)} King County census tracts, straight-line distance from each tract centroid to the nearest recorded OPEN Washington hospital has median **{np.median(dist):.1f} km**, 90th percentile **{np.percentile(dist,90):.1f} km**, and maximum **{dist.max():.1f} km**. The farthest tract is {maxrow.tract_name} ({maxrow.GEOID}); its nearest recorded WA facility is in {maxrow.nearest_open_wa_hospital_county} County.

## Geographic exceptions
Using explicit screening cutoffs, **{count_over10}/{len(out)} ({100*count_over10/len(out):.1f}%)** tract centroids are at least 10 km from a recorded OPEN WA hospital; **{count_over20}/{len(out)} ({100*count_over20/len(out):.1f}%)** are at least 20 km away. Those tracts contain an estimated {pop_over10:,.0f} ({100*pop_over10/pop.sum():.1f}%) and {pop_over20:,.0f} ({100*pop_over20/pop.sum():.1f}%) residents, respectively. These are tract-level population overlays, not counts of people individually measured at home. The nearest recorded provider is outside King County for {int(out.nearest_is_outside_king_county.sum())} tracts ({100*county_nearest_share:.1f}%), confirming that county borders must not limit the proximity search. Restricting destinations to King County alone adds a median {np.median(penalty):.1f} km to tract distances (maximum {np.max(penalty):.1f} km).

## Strength and limits
Evidence is **strong for rejecting the count as a measure of within-county geographic variation**, because one count cannot distinguish the observed tract distance distribution and long-distance tails. It is **not evidence that residents lack care or that service is insufficient**. Distances are geometric, from tract centroids (point-on-surface sensitivity: {int((cent10!=surf10).sum())} tracts change 10-km classification), not road travel, actual residence locations, capacity, eligibility, quality, or travel barriers. Hospital inventory status/date and dataset completeness are unspecified; only records marked OPEN in the supplied data are included. Cross-county candidates are included within Washington; out-of-state sources are not evaluated. ACS tract population estimates provide weighting context but do not convert tract centroids into individual access measures. Cutoffs of 10 and 20 km are descriptive screens, not clinical standards.

**Decision:** Keep the count only as a county inventory descriptor; pair it with tract-level proximity distribution and tail measures for spatial assessment.
'''
(OUT/'decision_note.md').write_text(note)
state={
 'objective':'Assess whether King County count of recorded OPEN hospitals represents within-county geographic proximity, using tract-level distances.',
 'definitions':{'eligible_destination':'hospitals.csv rows with status OPEN and state WA; county count uses county_fips 53033','origin':'centroid of each King County census tract polygon in EPSG:32610','distance':'nearest straight-line Euclidean distance in UTM meters, reported km/mi; not route access','exceptions':'centroid distances >=10 km and >=20 km as descriptive screening thresholds'},
 'method':'One-to-one join 2020-era unspecified tract polygon keys to ACS WA population by GEOID; compute nearest neighbor from projected tract centroids to all OPEN WA hospital point records; compare with King-only nearest and point-on-surface sensitivity.',
 'inputs':[{'path':'hospitals.csv','provenance':'provided input','date':'not specified','units':'lat/lon coordinates; hospital records','verified':f'{len(hosp)} rows; WA OPEN {len(wa_open)}; King OPEN {len(king_open)} unique IDs'}, {'path':'tracts_wa.gpkg','provenance':'provided input','date':'not specified','units':'census tract polygons, EPSG:4326','verified':f'{len(tracts)} King County tracts'}, {'path':'acs_wa.csv','provenance':'provided input','date':'not specified','units':'estimated persons by tract','verified':f'complete King GEOID join; sum {pop.sum():.0f}'}],
 'artifacts':['results.csv','decision_note.md','analysis.py'],
 'completed_operations':['Validated target county/FIPS and unique hospital IDs','Joined 495 King tracts to population estimates','Computed centroid nearest-open-WA distances and King-only comparator','Computed tract and population-weighted distributions, tail counts and alternate-origin sensitivity'],
 'validation':{'tract_count_495':len(out)==495,'unique_population_join':True,'all_tract_population_nonmissing':bool(out.population_est.notna().all()),'county_hospital_unique_ids':len(king_open)==king_open.hospital_id.nunique(),'state_hospital_coordinates_complete':bool(wa_open[['latitude','longitude']].notna().all().all()),'outputs_written':True},
 'unresolved_assumptions':['Hospital inventory completeness and reference date unknown','No routing network; geometric proximity only','County/WA source scope; out-of-state hospitals not included','Centroid distances are not individual residence distances','10/20 km are descriptive, not normative thresholds'],
 'next_action':'Interpret result as evidence about geographic variation only; do not infer travel-time access or service sufficiency.'
}
(OUT/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps(metrics,indent=2))
print('wrote',OUT/'results.csv',OUT/'decision_note.md',OUT/'skill_task_state.json')
'''
(ws/'analysis.py').write_text(script)
print('created analysis.py')