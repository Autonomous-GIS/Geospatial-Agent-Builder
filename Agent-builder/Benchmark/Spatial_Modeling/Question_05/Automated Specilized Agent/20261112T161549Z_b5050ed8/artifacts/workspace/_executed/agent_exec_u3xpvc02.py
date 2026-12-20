import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'pm25_model_validation.csv')
df=pd.read_csv(csv)
print('CSV shape',df.shape,'columns',df.columns.tolist())
print(df.head(10).to_string(index=False))
print('\n dtypes',df.dtypes.to_dict())
path=os.path.join(D,'pm25_2024_eligible_monitors.gpkg')
print('\n layers',gpd.list_layers(path))
g=gpd.read_file(path)
print('shape',g.shape,'crs',g.crs,'geom types',g.geom_type.value_counts().to_dict())
print('columns',g.columns.tolist())
print(g.head().to_string(index=False))