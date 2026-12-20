import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
nta=gpd.read_file(os.path.join(D,'nta_population_brooklyn.gpkg'))
print(nta.shape, nta.crs, nta.columns.tolist())
print(nta.head(5).drop(columns='geometry').to_string(index=False))
print('\nboros',nta.select_dtypes('object').head(0).columns.tolist())
print(nta['boroname'].value_counts(dropna=False) if 'boroname' in nta else 'no boroname')
print('\nselected keys')
for f in ['nta_population_brooklyn.gpkg','park_property_area_nta.gpkg']:
 x=gpd.read_file(os.path.join(D,f)); print(f, x.shape, x.crs)
 print('counts name?')
 print(x.select_dtypes('object').columns.tolist())