import os, geopandas as gpd, pandas as pd
D=os.environ['AGENT_DATA_DIR']
r=gpd.read_file(D+'/roads_pa.gpkg', rows=3)
c=gpd.read_file(D+'/counties.geojson')
h=pd.read_csv(D+'/hospitals.csv')
print('roads CRS',r.crs,'columns',r.columns.tolist(),'sample',r[['geometry']].to_string(index=False))
print('county crs',c.crs,'cols',c.columns.tolist())
print(c[c.NAME.str.contains('Centre',case=False,na=False)][['GEOID','NAME','STATEFP','COUNTYFP']].to_string(index=False))
print('hospitals n',len(h),'subset',h[(h.state=='PA')&(h.county.str.casefold()=='centre')].to_string(index=False))