import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
print('gpd',gpd.__version__)
tract=gpd.read_file(root/'tracts_az.gpkg')
print('tracts',len(tract),'crs',tract.crs,'columns',tract.columns.tolist())
print(tract.drop(columns='geometry').head(3).to_string())
h=pd.read_csv(root/'hospitals.csv')
print('hospitals',len(h),'cols',h.columns.tolist());print(h.head(5).to_string())
print(h.dtypes.to_string())
