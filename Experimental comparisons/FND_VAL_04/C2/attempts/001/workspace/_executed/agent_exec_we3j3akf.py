import geopandas as gpd, os, time
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
p=root/'roads_wa.gpkg'
t=time.time()
rg=gpd.read_file(p,layer='roads',where="county_geoid='53033'")
print('county tagged',len(rg),'crs',rg.crs,'geom',rg.geom_type.value_counts().to_dict(),'null',int(rg.geometry.isna().sum()),'empty',int(rg.geometry.is_empty.sum()),'invalid',int((~rg.geometry.is_valid & rg.geometry.notna()).sum()),'elapsed',time.time()-t)
print('bbox',rg.total_bounds,'RTTYP',rg.RTTYP.value_counts(dropna=False).to_dict(),'MTFCC',rg.MTFCC.value_counts(dropna=False).to_dict())
