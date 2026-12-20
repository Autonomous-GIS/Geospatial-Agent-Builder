import pandas as pd, geopandas as gpd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(b/'hospitals.csv'); p=pd.read_csv(b/'county_population.csv'); c=gpd.read_file(b/'counties.geojson')
print('h',h.shape,h.columns.tolist()); print(h.head().to_string(index=False)); print(h.dtypes.to_string())
print('\npop',p.shape,p.columns.tolist()); print(p.head().to_string(index=False)); print(p.dtypes.to_string())
print('\ncounty',c.shape,c.columns.tolist(),c.crs); print(c.head().to_string(index=False))