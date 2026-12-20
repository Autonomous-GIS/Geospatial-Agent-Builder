import os, pathlib, json, math
import pandas as pd, geopandas as gpd
from shapely.ops import unary_union
from shapely.geometry import mapping
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True,parents=True)
CRS='EPSG:32618'; R=10000.0; QS=64
# Read and join explicit tract population
tr=gpd.read_file(b/'tracts_pa.gpkg')
tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
a=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); a['GEOID']=a.GEOID.str.zfill(11)
assert tr.GEOID.is_unique and a.GEOID.is_unique and set(tr.GEOID)==set(a.GEOID)
tr=tr.merge(a[['GEOID','total_population_est']],on='GEOID',validate='one_to_one')
tr['total_population_est']=pd.to_numeric(tr.total_population_est,errors='raise')
co=gpd.read_file(b/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5)
centre=co[co.GEOID.eq('42027')].to_crs(CRS)
assert len(centre)==1
ctr=tr[tr.GEOID.str.startswith('42027')].copy().to_crs(CRS)
assert len(ctr)==41 and ctr.total_population_est.notna().all()
# coordinate-defined facility points. OPEN by exact recorded status; spatial screen covers hospitals in any state.
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'})
h['hospital_id']=h.hospital_id.astype(str)
h=h[h.status.eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(CRS)
county_geom=centre.geometry.iloc[0]
hg['distance_to_centre_km']=hg.geometry.distance(county_geom)/1000
sites=hg[hg.distance_to_centre_km <= 10].copy()
print('selected facilities',len(sites),'states',sites.state.value_counts().to_dict(),'counties',sites.county_fips.value_counts().head().to_dict())
print(sites[['hospital_id','name','state','county','county_fips','type','distance_to_centre_km']].sort_values('distance_to_centre_km').to_string(index=False))
print('in county by fips',sum(sites.county_fips.astype(str).str.zfill(5)=='42027'),'outside',sum(sites.county_fips.astype(str).str.zfill(5)!='42027'))
print('duplicate coords',sites.geometry.duplicated().sum())
# union buffers, use high-resolution projected Euclidean circles. Clip to resident geography (county), not to hospital geography.
buffers=[g.buffer(R,quad_segs=QS) for g in sites.geometry]
union=unary_union(buffers)
inside=union.intersection(county_geom)
# area allocation; bounds are polygon-count support extrema (fully included tracts vs any positive covered area)
records=[]
for row in ctr.itertuples():
    inter=row.geometry.intersection(inside)
    inter_area=inter.area if not inter.is_empty else 0.0
    src_area=row.geometry.area
    frac=min(1.0,max(0.0,inter_area/src_area))
    # Tiny floating error guard; all geometries valid and geographic intersections should be subset.
    fully=(row.geometry.difference(inside).area <= 1.0) # 1 m2 numerical tolerance
    anycov=(inter_area > 1.0)
    records.append({'GEOID':row.GEOID,'population':float(row.total_population_est),'tract_area_km2':src_area/1e6,
        'covered_area_km2':inter_area/1e6,'coverage_fraction':frac,'point_estimate':float(row.total_population_est)*frac,
        'lower_bound_population':float(row.total_population_est) if fully else 0.0,
        'upper_bound_population':float(row.total_population_est) if anycov else 0.0,
        'bound_status':'fully_covered' if fully else ('partially_covered' if anycov else 'not_covered'),
        'geometry':row.geometry})
res=gpd.GeoDataFrame(records,geometry='geometry',crs=CRS)
# Aggregate
pop_total=float(ctr.total_population_est.sum())
pnt=float(res.point_estimate.sum()); low=float(res.lower_bound_population.sum()); up=float(res.upper_bound_population.sum())
print('county pop',pop_total,'est/bounds',low,pnt,up,'percent',low/pop_total,pnt/pop_total,up/pop_total)
print('coverage area km2',inside.area/1e6,'tract coverage',res.bound_status.value_counts().to_dict(),'largest estimates',res.sort_values('point_estimate',ascending=False)[['GEOID','population','coverage_fraction','point_estimate','bound_status']].head(8).to_string(index=False))
