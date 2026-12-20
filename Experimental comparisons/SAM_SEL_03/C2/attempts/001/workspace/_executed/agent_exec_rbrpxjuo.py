import geopandas as gpd, pandas as pd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
path=base/'tracts_az.gpkg'
print('layers',gpd.list_layers(path))
gdf=gpd.read_file(path)
print('tracts shape',gdf.shape,'crs',gdf.crs,'geom',gdf.geom_type.value_counts().to_dict())
print(gdf.drop(columns='geometry').dtypes)
print(gdf.drop(columns='geometry').head(3).to_string(index=False))
h=pd.read_csv(base/'hospitals.csv')
print('\nhospital shape',h.shape,'columns',h.columns.tolist())
print(h.dtypes)
print(h.head(4).to_string(index=False))
print('open statuses',h['status'].value_counts(dropna=False).head(20).to_dict() if 'status' in h else '')