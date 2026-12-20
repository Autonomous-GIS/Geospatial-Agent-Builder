import pandas as pd, geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(p); print(df.shape); print(df.columns.tolist()); print(df.head().to_string()); print(df.dtypes.to_string())
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); print('county',g.shape,g.crs,g.columns.tolist()); print(g.head().to_string())