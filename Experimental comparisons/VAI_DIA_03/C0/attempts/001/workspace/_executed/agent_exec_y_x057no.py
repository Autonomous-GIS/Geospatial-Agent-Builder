import geopandas as gpd,os
from shapely.ops import unary_union
root=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(root,'counties.geojson')); t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg')); c=c[c.GEOID=='12086']; t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy(); cp=c.to_crs(5070).geometry.iloc[0]; t=t.to_crs(5070); t['out_km2']=t.geometry.apply(lambda g:g.difference(cp).area/1e6);t['overlap_pct']=t.geometry.apply(lambda g:g.intersection(cp).area/g.area*100)
print('bounds county',c.total_bounds,'tract',gpd.GeoSeries(t.geometry).to_crs(4326).total_bounds)
print(t.sort_values('out_km2',ascending=False)[['GEOID','NAME','out_km2','overlap_pct']].head(20).to_string(index=False))
