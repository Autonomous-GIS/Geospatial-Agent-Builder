import os,geopandas as gpd,pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
a=gpd.read_file(D/'nta_brooklyn.gpkg',layer='nta_brooklyn',fid_as_index=True).rename_axis('source_fid').reset_index().sort_values('source_fid').set_index('source_fid')
b=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='nta2020_bk_source').sort_values('source_fid').set_index('source_fid')
for c in a.columns:
 if c=='geometry':continue
 x=a[c].astype('string').fillna('<NULL>');y=b[c].astype('string').fillna('<NULL>')
 if (x!=y).any():print('mismatch',c,int((x!=y).sum()))
print('geometry exact zero tol',all(x.equals_exact(y,0) for x,y in zip(a.geometry,b.geometry)))
