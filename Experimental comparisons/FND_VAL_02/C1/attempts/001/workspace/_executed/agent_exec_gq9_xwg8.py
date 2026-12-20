import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'); g=gpd.read_file(p,layer='roads'); c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print('county assoc distribution',g.county_geoid.value_counts().head(20).to_dict(), 'n',g.county_geoid.nunique())
print('state',g.state_code.value_counts(dropna=False).to_dict())
print('wa county polygons',c[c.STATEFP=='53'][['GEOID','NAME']].sort_values('GEOID').to_string(index=False))
print('King count',sum(g.county_geoid=='53033'))
