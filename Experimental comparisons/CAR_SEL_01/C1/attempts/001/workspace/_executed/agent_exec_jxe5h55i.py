import os, pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
print('csv size',os.path.getsize(root+'/acs_fl.csv'),'gpkg size',os.path.getsize(root+'/tracts_fl.gpkg'))
df=pd.read_csv(root+'/acs_fl.csv',nrows=5)
print('csv cols',list(df.columns)); print(df.to_string(index=False))
g=gpd.read_file(root+'/tracts_fl.gpkg', rows=5)
print('g cols',g.columns.tolist(), 'crs',g.crs, 'types',g.geom_type.value_counts().to_dict()); print(g.drop(columns='geometry').to_string(index=False))