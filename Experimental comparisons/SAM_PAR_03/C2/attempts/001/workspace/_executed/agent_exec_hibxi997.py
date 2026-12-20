import geopandas as gpd, pandas as pd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
print('layers',gpd.list_layers(base/'tracts_az.gpkg'))
df=pd.read_csv(base/'hospitals.csv')
print('hosp shape',df.shape,'cols',df.columns.tolist()); print(df.head(5).to_string(index=False)); print(df.dtypes.to_string())
