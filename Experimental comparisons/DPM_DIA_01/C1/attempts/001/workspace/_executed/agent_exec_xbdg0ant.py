import geopandas as gpd, os, pandas as pd, numpy as np, fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
r=gpd.read_file(p,layer='roads')
c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print('roads',len(r),'crs',r.crs)
for col in r.columns[:-1]:
 print('\n',col,'null',r[col].isna().sum(),'unique',r[col].nunique(dropna=False),'top',r[col].value_counts(dropna=False).head(10).to_dict())
print('county king:', c[c.NAME.str.contains('King',case=False)][['GEOID','NAME']].to_string(index=False))
