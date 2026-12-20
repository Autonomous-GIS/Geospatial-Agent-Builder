import os,pandas as pd, geopandas as gpd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(w/'coverage_audit.csv');print(a.to_string(index=False))
g=gpd.read_file(w/'validated_tracts.gpkg'); print('gpkg',g.shape,g.crs,'valid',g.geometry.is_valid.all());print(g.columns.tolist()); print(g['exclusion_reason'].value_counts().to_dict()); print('rates',g.poverty_rate_pct.min(),g.poverty_rate_pct.max());print('areas',g.land_area_m2.sum())
print('share pop',4816961/4838303*100,'land',4300334434/4421854725*100,'tract',1102/1115*100)
