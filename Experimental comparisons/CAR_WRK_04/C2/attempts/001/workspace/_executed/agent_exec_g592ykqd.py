import os, pandas as pd, geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['acs_pa.csv','hospitals.csv']:
 d=pd.read_csv(r/f)
 print('\n',f,d.shape, list(d.columns))
 print(d.head(4).to_string(index=False))
 print(d.dtypes.to_dict())
g=gpd.read_file(r/'tracts_pa.gpkg')
print('\nGPKG',g.shape,g.columns.tolist(), 'CRS',g.crs,'geom',g.geom_type.value_counts().to_dict())
print(g.head(2).drop(columns='geometry').to_string(index=False))
print('versions',gpd.__version__,pd.__version__)
