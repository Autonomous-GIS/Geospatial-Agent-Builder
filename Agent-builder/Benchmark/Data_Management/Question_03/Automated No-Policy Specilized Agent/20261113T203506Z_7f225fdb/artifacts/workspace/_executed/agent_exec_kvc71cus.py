import os
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import geopandas as gpd, pandas as pd
p=os.environ['AGENT_WORKSPACE']+'/brooklyn_facilities_analysis.gpkg'
f=gpd.read_file(p,layer='facilities')
print(f[['uid','nta2020','nta2020_spatial','nta_match_status']].head().to_string(index=False))
print(f.nta_match_status.value_counts(dropna=False).to_dict())
print('source null geoms/non', f.loc[f.nta2020.isna(),'geometry_status'].value_counts().to_dict())
print('source null with spatial code',int((f.nta2020.isna()&f.nta2020_spatial.notna()).sum()))
