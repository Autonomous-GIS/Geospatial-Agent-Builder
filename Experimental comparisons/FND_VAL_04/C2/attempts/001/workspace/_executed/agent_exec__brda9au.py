import geopandas as gpd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(root/'counties.geojson')
print(c.loc[c.GEOID=='53033', ['GEOID','NAME','STATEFP','geometry']].drop(columns='geometry').to_dict('records'))
king=c.loc[c.GEOID=='53033']
print('king geom bounds',king.total_bounds, 'area km2 in 4326 invalid units ignored')
t=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts',where="STATEFP='53' AND COUNTYFP='033'")
print('tracts',len(t),'unique GEOID',t.GEOID.nunique(), 'bounds',t.total_bounds,'crs',t.crs)
