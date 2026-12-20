import os, json, platform
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import Point

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True, parents=True)
H=pd.read_csv(root/'hospitals.csv'); T=gpd.read_file(root/'tracts_pa.gpkg'); C=gpd.read_file(root/'counties.geojson')
cf='42027'; target=T[T['GEOID'].astype(str).str.startswith(cf)].copy()
assert len(target)==41 and target.GEOID.is_unique
# Internal point coordinates supplied by Census; explicitly use these rather than polygon centroids.
lat=pd.to_numeric(target.INTPTLAT, errors='coerce').to_numpy(); lon=pd.to_numeric(target.INTPTLON, errors='coerce').to_numpy()
assert np.isfinite(lat).all() and np.isfinite(lon).all()
# Validate local county boundary and geometry, then metric projection.
county=C[C.GEOID.astype(str)==cf].copy(); assert len(county)==1 and county.geometry.iloc[0].is_valid
county=county.to_crs('EPSG:4326'); pts_ll=gpd.GeoSeries([Point(x,y) for x,y in zip(lon,lat)],crs='EPSG:4326')
inside=np.asarray(pts_ll.within(county.geometry.iloc[0]))
# Keep open inventory facilities with valid coordinates; all hospital types retained because no care-specific request.
openh=H[(H.status=='OPEN') & H.latitude.notna() & H.longitude.notna()].copy()
assert openh.hospital_id.notna().all() and openh.hospital_id.is_unique
assert openh.latitude.between(-90,90).all() and openh.longitude.between(-180,180).all()
# Local UTM zone 18N, suitable for Centre County and surrounding PA region.
tr=Transformer.from_crs('EPSG:4326','EPSG:26918',always_xy=True)
ox,oy=tr.transform(lon,lat); hx,hy=tr.transform(openh.longitude.to_numpy(),openh.latitude.to_numpy())
htree=cKDTree(np.column_stack([hx,hy])); dist,idx=htree.query(np.column_stack([ox,oy]),k=1)
nearest=openh.iloc[idx].reset_index(drop=True)
outdf=pd.DataFrame({
 'tract_geoid':target.GEOID.astype(str).to_numpy(), 'tract_name':target.NAMELSAD.astype(str).to_numpy(),
 'county_geoid':cf, 'tract_internal_point_lat':lat, 'tract_internal_point_lon':lon,
 'nearest_hospital_dist_m':dist, 'nearest_hospital_dist_km':dist/1000,
 'nearest_hospital_id':nearest.hospital_id.to_numpy(),
 'nearest_hospital_type':nearest.type.to_numpy(), 'nearest_hospital_status':nearest.status.to_numpy(),
 'nearest_hospital_county':nearest.county.to_numpy(), 'nearest_hospital_state':nearest.state.to_numpy(),
 'nearest_hospital_county_fips':nearest.county_fips.to_numpy()
}).sort_values('tract_geoid')
# County inventory counts are by distinct hospital_id and reported status, not inferred from point-in-polygon.
county_records=H[H.county_fips==int(cf)]
county_context=pd.DataFrame([{
 'county_name':'Centre','county_fips':cf,'state':'PA','tract_count':len(outdf),
 'hospital_inventory_count_all_status':county_records.hospital_id.nunique(),
 'hospital_inventory_count_open':county_records.loc[county_records.status=='OPEN','hospital_id'].nunique(),
 'hospital_inventory_count_closed':county_records.loc[county_records.status=='CLOSED','hospital_id'].nunique(),
 'tracts_internal_points_within_county_boundary':int(inside.sum()),
 'nearest_open_hospital_dist_km_min':outdf.nearest_hospital_dist_km.min(),
 'nearest_open_hospital_dist_km_median_unweighted_tract':outdf.nearest_hospital_dist_km.median(),
 'nearest_open_hospital_dist_km_mean_unweighted_tract':outdf.nearest_hospital_dist_km.mean(),
 'nearest_open_hospital_dist_km_p90_unweighted_tract':outdf.nearest_hospital_dist_km.quantile(.9),
 'nearest_open_hospital_dist_km_max':outdf.nearest_hospital_dist_km.max(),
 'inventory_open_facility_count_used_for_proximity':len(openh),
 'proximity_metric':'Euclidean straight-line distance; EPSG:26918 metres converted to km'
}])
# QC: independent brute-force distances for contrasting near/far/middle tract points.
D=np.sqrt(((np.column_stack([ox,oy])[:,None,:]-np.column_stack([hx,hy])[None,:,:])**2).sum(axis=2))
assert np.allclose(D.min(axis=1),dist,atol=1e-6)
assert (outdf.nearest_hospital_dist_m>=0).all() and outdf.nearest_hospital_id.notna().all()
assert county_records.hospital_id.nunique()==3 and len(outdf)==41
outdf.to_csv(out/'tract_proximity.csv',index=False,float_format='%.6f')
county_context.to_csv(out/'county_context.csv',index=False,float_format='%.6f')
print('tracts',len(outdf),'open facilities',len(openh),'county counts',county_context.iloc[0][['hospital_inventory_count_all_status','hospital_inventory_count_open','hospital_inventory_count_closed']].to_dict())
print('boundary internal points inside',inside.sum(),'of',len(inside))
print('distance km min/median/mean/p90/max',outdf.nearest_hospital_dist_km.min(),outdf.nearest_hospital_dist_km.median(),outdf.nearest_hospital_dist_km.mean(),outdf.nearest_hospital_dist_km.quantile(.9),outdf.nearest_hospital_dist_km.max())
print('near IDs rows',outdf.nsmallest(2,'nearest_hospital_dist_km')[['tract_geoid','nearest_hospital_dist_km','nearest_hospital_id','nearest_hospital_county']].to_dict('records'))
print('far rows',outdf.nlargest(2,'nearest_hospital_dist_km')[['tract_geoid','nearest_hospital_dist_km','nearest_hospital_id','nearest_hospital_county']].to_dict('records'))