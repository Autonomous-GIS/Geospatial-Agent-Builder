import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','acs_wa.csv']:
 d=pd.read_csv(r/f,nrows=5); print('\n',f,d.columns.tolist());print(d.to_string(index=False))
print(gpd.list_layers(r/'tracts_wa.gpkg'))
