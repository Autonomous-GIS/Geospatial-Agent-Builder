import os, pandas as pd, geopandas as gpd, numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(base+'/hospitals.csv', dtype={'hospital_id':'string','county_fips':'string'})
t=gpd.read_file(base+'/tracts_pa.gpkg')
c=gpd.read_file(base+'/counties.geojson')
# Resolve target county from authoritative county identifiers.
co=c[(c.STATEFP.astype(str).str.zfill(2)=='42') & (c.COUNTYFP.astype(str).str.zfill(3)=='027')]
assert len(co)==1 and co.iloc[0].NAME=='Centre'
tracts=t[(t.STATEFP.astype(str).str.zfill(2)=='42') & (t.COUNTYFP.astype(str).str.zfill(3)=='027')].copy()
assert len(tracts)>0
# Use active general acute-care hospitals in the PA inventory; all statewide PA points
# are retained so cross-county destinations are eligible.
pa=h[h.state.eq('PA')].copy()
active=pa[pa.status.str.upper().eq('OPEN')].copy()
qual=active[active.type.str.upper().eq('GENERAL ACUTE CARE')].copy()
assert qual.hospital_id.notna().all() and qual.hospital_id.is_unique
assert qual.latitude.notna().all() and qual.longitude.notna().all()
# Census-provided tract internal point coordinates, rather than polygon geometric centroids.
lat=pd.to_numeric(tracts.INTPTLAT.str.replace('+','',regex=False), errors='coerce')
lon=pd.to_numeric(tracts.INTPTLON, errors='coerce')
assert lat.notna().all() and lon.notna().all()
# UTM zone 18N suitable for local planar distance analysis in central Pennsylvania.
trans=Transformer.from_crs('EPSG:4326','EPSG:32618',always_xy=True)
ox,oy=trans.transform(lon.to_numpy(),lat.to_numpy())
hx,hy=trans.transform(qual.longitude.to_numpy(),qual.latitude.to_numpy())
tree=cKDTree(np.column_stack([hx,hy]))
d,idx=tree.query(np.column_stack([ox,oy]),k=1)
# Preserve deterministic association for closest facility when distances tie (sort by ID first).
qual=qual.sort_values('hospital_id',kind='stable').reset_index(drop=True)
hx,hy=trans.transform(qual.longitude.to_numpy(),qual.latitude.to_numpy())
tree=cKDTree(np.column_stack([hx,hy])); d,idx=tree.query(np.column_stack([ox,oy]),k=1)
nearest=qual.iloc[idx].reset_index(drop=True)
res=pd.DataFrame({
 'GEOID':tracts.GEOID.astype(str).to_numpy(),
 'tract_name':tracts.NAMELSAD.astype(str).to_numpy(),
 'internal_point_latitude':lat.to_numpy(),
 'internal_point_longitude':lon.to_numpy(),
 'nearest_hospital_id':nearest.hospital_id.astype(str).to_numpy(),
 'nearest_hospital_type':nearest.type.astype(str).to_numpy(),
 'nearest_hospital_county':nearest.county.astype(str).to_numpy(),
 'nearest_hospital_distance_km':d/1000,
 'county_open_general_acute_hospital_count':int(len(qual[qual.county.eq('Centre')]))
}).sort_values('GEOID')

# County inventory counts, with broad total and analytical definition made distinct.
centre=pa[pa.county.eq('Centre')]
centre_open=centre[centre.status.str.upper().eq('OPEN')]
centre_acute=centre_open[centre_open.type.str.upper().eq('GENERAL ACUTE CARE')]
counties_all=pa.groupby('county').size()
counties_active=active.groupby('county').size()
counties_acute=qual.groupby('county').size()
county_count=int(counties_acute.get('Centre',0))
context=pd.DataFrame([{
 'county':'Centre','state':'PA','county_fips':'42027','tract_count':len(tracts),
 'inventory_facility_records_all_status':len(centre),
 'inventory_open_facility_count_all_types':len(centre_open),
 'inventory_closed_facility_count_all_types':int((centre.status.str.upper()=='CLOSED').sum()),
 'qualifying_open_general_acute_hospital_count':county_count,
 'open_nonacute_facility_count':len(centre_open)-county_count,
 'county_population_denominator':'not supplied',
 'tract_nearest_distance_median_km':float(res.nearest_hospital_distance_km.median()),
 'tract_nearest_distance_min_km':float(res.nearest_hospital_distance_km.min()),
 'tract_nearest_distance_max_km':float(res.nearest_hospital_distance_km.max()),
 'tracts_within_10km_count':int((res.nearest_hospital_distance_km<=10).sum()),
 'tracts_beyond_10km_count':int((res.nearest_hospital_distance_km>10).sum()),
 'PA_counties_with_acute_inventory_count':int(counties_acute.size),
 'PA_county_mean_open_general_acute_hospitals':float(counties_acute.reindex(pd.Index(pa.county.dropna().unique())).fillna(0).mean())
}])
# Save outputs
os.makedirs(out,exist_ok=True)
res.to_csv(out+'/tract_proximity.csv',index=False,float_format='%.4f')
context.to_csv(out+'/county_context.csv',index=False,float_format='%.4f')
print('tract count',len(res),'qual PA',len(qual),'Centre all/open/acute',len(centre),len(centre_open),county_count)
print('dist km summary',res.nearest_hospital_distance_km.describe().to_dict())
print('nearby hospital frequencies',res.nearest_hospital_id.value_counts().to_dict())
print('county context',context.to_dict('records'))