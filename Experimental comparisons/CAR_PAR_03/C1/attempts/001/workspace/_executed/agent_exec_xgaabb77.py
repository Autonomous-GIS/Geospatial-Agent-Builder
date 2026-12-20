import geopandas as gpd,pandas as pd,os
root=os.environ['AGENT_DATA_DIR']
p=os.path.join(root,'tracts_az.gpkg'); t=os.path.join(root,'acs_az.csv')
g=gpd.read_file(p); print(g.shape,g.crs,g.dtypes); print(g.head().to_string())
df=pd.read_csv(t,nrows=5); print(df.shape,df.columns.tolist());print(df.to_string())