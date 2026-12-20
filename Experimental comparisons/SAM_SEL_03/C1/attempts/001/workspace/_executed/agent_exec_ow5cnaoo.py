import geopandas as gpd,pandas as pd,os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(root/'tracts_az.gpkg')
h=pd.read_csv(root/'hospitals.csv')
print(g.shape,g.crs, g.columns.tolist()); print(g.head(2).to_string());print(h.shape,h.columns.tolist());print(h.head(5).to_string());print(h.dtypes.to_string())