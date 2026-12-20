import os, geopandas as gpd, pathlib, pandas as pd, numpy as np, sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from analysis import king_county_inputs,indexed_nearest,TARGET_CRS
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
orig, kr=king_county_inputs(D/'tracts_wa.gpkg',D/'roads_wa.gpkg')
allr=gpd.read_file(D/'roads_wa.gpkg',layer='roads').to_crs(TARGET_CRS)
allr=allr.loc[allr.geometry.notna() & ~allr.geometry.is_empty].copy()
county=indexed_nearest(orig,kr)
state=indexed_nearest(orig,allr)
comp=county[['GEOID','LINEARID','distance_m']].merge(state[['GEOID','LINEARID','distance_m']],on='GEOID',suffixes=('_king','_all'))
diff=comp.distance_m_king-comp.distance_m_all
print('county vs WA: any dist diff >1um',int((diff.abs()>1e-6).sum()),'max m',float(diff.max()),'all distance changes',int((diff!=0).sum()),'ids different',int((comp.LINEARID_king!=comp.LINEARID_all).sum()))
if (diff.abs()>1e-6).any(): print(comp.loc[diff.abs()>1e-6].head(15).to_string(index=False))
print('all rows',len(allr),'king',len(kr))