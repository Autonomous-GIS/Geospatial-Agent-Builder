import pandas as pd, numpy as np, pathlib, json, geopandas as gpd, os
from pyproj import Geod, CRS
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'tract_road_method_comparison.csv')
base=d.roads_unique_clipped_km
stats={}
for c in ['roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km','roads_tract_only_no_county_clip_km','roads_raw_intersection_km']:
 delta=d[c]-base
 pct=100*delta/base.replace(0,np.nan)
 stats[c]={'sum_km':float(d[c].sum()),'net_delta_km':float(delta.sum()),'tracts_different':int((abs(delta)>1e-5).sum()),'median_abs_delta_km':float(abs(delta).median()),'max_abs_delta_km':float(abs(delta).max()),'max_abs_geoid':str(d.GEOID.iloc[abs(delta).argmax()]),'pct_min':float(pct.min()),'pct_max':float(pct.max()),'median_abs_pct':float(abs(pct).median())}
print(json.dumps({'stats':stats,'boundary_removed_km':d.shared_boundary_duplicate_removed_km.sum(),'tracts_with_boundary_dup':int((d.shared_boundary_duplicate_removed_km>1e-6).sum()),'largest_boundary_dup':d.loc[d.shared_boundary_duplicate_removed_km.idxmax(),['GEOID','shared_boundary_duplicate_removed_km']].to_dict(),'county_clip_reduction_tracts_affected':int((d.county_clip_reduction_vs_tract_only_km>1e-5).sum()),'county_clip_reduction_max':d.loc[d.county_clip_reduction_vs_tract_only_km.idxmax(),['GEOID','county_clip_reduction_vs_tract_only_km']].to_dict(),'max clipped':d.loc[d.roads_unique_clipped_km.idxmax(),['GEOID','roads_unique_clipped_km']].to_dict(),'min positive':d.loc[d.roads_unique_clipped_km.idxmin(),['GEOID','roads_unique_clipped_km']].to_dict(),'sums':d.select_dtypes('number').sum().to_dict()},indent=2))
# geodesic on projected county-clipped geometry by transforming back
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); roads=roads[roads.county_geoid=='42027'].copy().reset_index(drop=True)
tracts=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); county=gpd.read_file(root/'counties.geojson'); county=county[county.GEOID.astype(str)=='42027'].to_crs('EPSG:26918').geometry.iloc[0]
r=roads.to_crs('EPSG:26918'); r.geometry=r.geometry.map(lambda g:g.intersection(county)); r=r[r.geometry.length>1e-8]
rr=r.to_crs('EPSG:4326'); geod=Geod(ellps='WGS84'); gsum=rr.geometry.map(geod.geometry_length).sum(); psum=r.length.sum()
print('final county geod planar',psum/1000,gsum/1000,(psum/gsum-1)*100)
