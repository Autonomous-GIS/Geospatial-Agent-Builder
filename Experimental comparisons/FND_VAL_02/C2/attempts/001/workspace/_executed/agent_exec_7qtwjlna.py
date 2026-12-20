import os, json, geopandas as gpd, pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
road_path=root/'roads_wa.gpkg'; county_path=root/'counties.geojson'
roads=gpd.read_file(road_path,layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
c=gpd.read_file(county_path,where="STATEFP = '53'")
print('roads',roads.shape, roads.crs, roads.dtypes.to_dict())
print('county WA',c.shape,c.crs, c[['GEOID','NAME']].sort_values('GEOID').to_string(index=False))
print('county IDs 53033',c.loc[c.GEOID=='53033',['NAME','GEOID']].to_dict('records'))
print('recorded geoid counts',roads.county_geoid.value_counts().head(10).to_dict(), 'King',int((roads.county_geoid=='53033').sum()))
print('state vals',roads.state_code.value_counts().to_dict())
print('king bbox',c.loc[c.GEOID=='53033'].total_bounds)