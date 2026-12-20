import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_az.gpkg')); a=pd.read_csv(os.path.join(D,'acs_az.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('shapes',len(t),'pima shapes',sum((t.STATEFP=='04')&(t.COUNTYFP=='019')),'acs',len(a),'pima acs',len(a[(a.state.astype(str).str.zfill(2)=='4')&(a.county.astype(str).str.zfill(3)=='19')]))
print('geoids examples', t.GEOID.head().tolist(), a.GEOID.head().tolist())
print('libs')
import matplotlib; print(matplotlib.__version__)