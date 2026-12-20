import geopandas as gpd, pandas as pd, os
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson')
print(c[c.GEOID=='53033'][['GEOID','STATEFP','COUNTYFP','NAME','LSAD','CENSUSAREA']].to_string(index=False))
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg')
print('shape',r.shape,'bounds',r.total_bounds,'crs',r.crs)
for col in r.columns.drop('geometry'):
 s=r[col]
 print('\n',col,'null',s.isna().sum(),'unique',s.nunique(dropna=False),'top',s.value_counts(dropna=False).head(15).to_dict())
print('geometry types',r.geom_type.value_counts().to_dict(),'empty',r.geometry.is_empty.sum(),'invalid',(~r.geometry.is_valid).sum())