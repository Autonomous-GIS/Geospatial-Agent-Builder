import geopandas as gpd, os, pandas as pd
root=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'")
print('county',len(c),c[['GEOID','NAME','CENSUSAREA']].to_dict('records'),c.total_bounds)
t=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'")
print('tracts',len(t),t[['GEOID','NAME','ALAND','AWATER']].head().to_dict('records'))
r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
print('roads',len(r)); print('county values',r.county_geoid.value_counts().head().to_dict()); print('county match',sum(r.county_geoid=='53033')); print('state',r.state_code.value_counts().head().to_dict()); print('mtfcc',r.MTFCC.value_counts().to_dict()); print('rttyp',r.RTTYP.value_counts(dropna=False).to_dict()); print('null geom',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'bounds',r.total_bounds)