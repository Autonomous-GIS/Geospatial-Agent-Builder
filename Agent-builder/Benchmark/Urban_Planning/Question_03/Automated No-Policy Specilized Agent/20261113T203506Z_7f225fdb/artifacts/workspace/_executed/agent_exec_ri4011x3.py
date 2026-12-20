import os, pandas as pd, geopandas as gpd, json
D=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(D+'/bronx_housing_allocation_scenarios.csv').to_string(index=False))
for f in ['nta_bronx.gpkg','schools_bronx.gpkg','bronx_housing_population_allocated.gpkg','bronx_housing_equal_nta_allocated.gpkg']:
 p=D+'/'+f
 x=gpd.read_file(p)
 print('\n',f, 'rows',len(x),'crs',x.crs,'columns',list(x.columns))
 print(x.drop(columns='geometry').head(4).to_string(index=False))