import os, geopandas as gpd, pandas as pd
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']); gp=out/'harris_hospital_intensity.gpkg'
for layer in gpd.list_layers(gp).name:
 x=gpd.read_file(gp,layer=layer);print(layer,len(x),x.crs,x.geometry.geom_type.value_counts().to_dict())
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print('ids',h.hospital_id.nunique(),len(h),'duplicates',h.hospital_id.duplicated().sum(),'status',h.status.value_counts(dropna=False).to_dict())
