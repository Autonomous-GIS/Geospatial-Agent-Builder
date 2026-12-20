import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; fp=gpd.read_file(os.path.join(D,'park_property_footprints_nyc.gpkg'))
b=fp[fp.borough=='B']
for c in ['mapped','retired','jurisdiction','class','typecategory','subcategory','waterfront']:
 print('\n',c, 'B',b[c].value_counts(dropna=False).head(20).to_dict(), 'all',fp[c].value_counts(dropna=False).head(10).to_dict())
print('\nBrooklyn samples mapped status')
print(b[['name311','borough','mapped','retired','jurisdiction','typecategory','subcategory','acres','park_data_semantics']].head(15).to_string(index=False))
print('geoms valid',fp.geometry.is_valid.sum(),'of',len(fp),'empty',fp.geometry.is_empty.sum(),'total bounds',fp.total_bounds)
