import geopandas as gpd, pathlib, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(D/'counties.geojson')
cc=c[(c['STATEFP']=='42') & (c['COUNTYFP']=='027')]
print(cc[['id','GEOID','STATEFP','COUNTYFP','NAME','CENSUSAREA']].to_string(index=False))
print('county crs',c.crs,'types',c.geom_type.value_counts().to_dict(),'empty',c.geometry.is_empty.sum(),'invalid',(~c.geometry.is_valid).sum())
print('county bounds',cc.total_bounds,'area',cc.geometry.area.values)
try:
 roads=gpd.read_file(D/'roads_pa.gpkg',layer='roads',bbox=tuple(cc.total_bounds),columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
 print('candidates',len(roads),'bounds',roads.total_bounds,'types',roads.geom_type.value_counts().to_dict(),'invalid',(~roads.geometry.is_valid).sum())
except Exception as e: print(type(e).__name__,str(e))