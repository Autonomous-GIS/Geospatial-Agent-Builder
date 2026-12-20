import os, pathlib, numpy as np, pandas as pd, geopandas as gpd, shapely, time
from scipy.spatial import cKDTree
src=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(src/'tracts_az.gpkg',layer='tracts')
t=g.loc[(g.STATEFP=='04')&(g.COUNTYFP=='013')].copy().reset_index(drop=True)
assert t.GEOID.is_unique and len(t)==1009
assert t.geometry.is_valid.all() and (~t.geometry.is_empty).all()
h=pd.read_csv(src/'hospitals.csv')
h=h.loc[(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy().reset_index(drop=True)
assert len(h)==1604 and h.hospital_id.notna().all()
# Project planar geometry and listed sites into local UTM Zone 12N; same fixed site set for all methods.
tp=t.to_crs('EPSG:26912')
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs('EPSG:26912')
# Geometry-derived points in projected metres.
methods={}
methods['centroid']=tp.geometry.centroid
methods['interior']=tp.geometry.representative_point()
# Source-provided Census internal point coordinates (not recomputed from geometry).
int_geoms=gpd.GeoSeries(gpd.points_from_xy(pd.to_numeric(t.INTPTLON),pd.to_numeric(t.INTPTLAT)),crs='EPSG:4326').to_crs('EPSG:26912')
methods['census_internal']=int_geoms
start=time.time()
poles=[]
for geom in tp.geometry:
    line=shapely.maximum_inscribed_circle(geom,tolerance=10.0)
    poles.append(shapely.Point(line.coords[0]))
methods['mic_pole']=gpd.GeoSeries(poles,index=tp.index,crs=tp.crs)
print('MIC secs',round(time.time()-start,2))
# Geometry validation.
for name,pts in methods.items():
 print(name,'types',pts.geom_type.value_counts().to_dict(),'missing',int(pts.isna().sum()),'covered',int(np.array([geom.covers(pt) for geom,pt in zip(tp.geometry,pts)]).sum()),'contains',int(np.array([geom.contains(pt) for geom,pt in zip(tp.geometry,pts)]).sum()))
# Execute nearest-point searches in the same projected metric coordinate system.
hxy=np.c_[hg.geometry.x.values,hg.geometry.y.values]
tree=cKDTree(hxy)
records=pd.DataFrame({'GEOID':t.GEOID,'tract_name':t.NAMELSAD})
locs={}
for name,pts in methods.items():
 xy=np.c_[pts.x.values,pts.y.values]; dist,idx=tree.query(xy,k=1)
 locs[name]=pts
 nearest=h.iloc[idx].reset_index(drop=True)
 records[f'{name}_distance_km']=dist/1000
 records[f'{name}_distance_mi']=dist/1609.344
 records[f'{name}_hospital_id']=nearest.hospital_id.astype(str)
 records[f'{name}_hospital_name']=nearest.name
 records[f'{name}_hospital_type']=nearest.type
 records[f'{name}_hospital_state']=nearest.state
 records[f'{name}_hospital_county']=nearest.county
 # representative location coordinates in geographic degrees
 loc_ll=pts.set_crs('EPSG:26912',allow_override=True).to_crs('EPSG:4326')
 records[f'{name}_lon']=loc_ll.x.values; records[f'{name}_lat']=loc_ll.y.values
for name in ['interior','census_internal','mic_pole']:
 records[f'{name}_delta_km_vs_centroid']=records[f'{name}_distance_km']-records['centroid_distance_km']
 records[f'{name}_abs_delta_km_vs_centroid']=records[f'{name}_delta_km_vs_centroid'].abs()
 records[f'{name}_nearest_hospital_changed_vs_centroid']=records[f'{name}_hospital_id']!=records['centroid_hospital_id']
records['max_minus_min_distance_km']=records[[f'{x}_distance_km' for x in methods]].max(axis=1)-records[[f'{x}_distance_km' for x in methods]].min(axis=1)
records.to_csv(ws/'tract_distance_sensitivity.csv',index=False,float_format='%.6f')
print('N output',len(records),'columns',len(records.columns))
for name in methods:
 delta=records[f'{name}_delta_km_vs_centroid'] if name!='centroid' else None
 if delta is not None:
  print(name,'distance abs delta km median/p90/max',np.quantile(delta.abs(),[.5,.9,1]).round(3),'signed min/max',delta.min().round(3),delta.max().round(3),'hospital changed',int(records[f'{name}_nearest_hospital_changed_vs_centroid'].sum()),'pct',round(100*records[f'{name}_nearest_hospital_changed_vs_centroid'].mean(),2))
print('distance centroid quantiles km',records.centroid_distance_km.quantile([0,.5,.9,.95,.99,1]).round(3).to_dict())
print('all methods envelope km median/p90/max',records.max_minus_min_distance_km.quantile([.5,.9,1]).round(3).to_dict())
print('csv size', (ws/'tract_distance_sensitivity.csv').stat().st_size)
