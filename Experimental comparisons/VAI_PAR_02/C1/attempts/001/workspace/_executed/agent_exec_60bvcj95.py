import os, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
print('CSV size',os.path.getsize(p+'/hospitals.csv'))
df=pd.read_csv(p+'/hospitals.csv', nrows=8)
print(df.to_string(index=False)); print('\ncols',pd.read_csv(p+'/hospitals.csv',nrows=0).columns.tolist())
print('tract layers',gpd.list_layers(p+'/tracts_fl.gpkg'))