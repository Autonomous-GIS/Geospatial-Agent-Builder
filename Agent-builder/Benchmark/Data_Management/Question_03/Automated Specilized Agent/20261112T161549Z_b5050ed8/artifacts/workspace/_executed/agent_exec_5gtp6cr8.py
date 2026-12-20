import os,geopandas as gpd,pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
a=gpd.read_file(D/'nta_brooklyn.gpkg',layer='nta_brooklyn',fid_as_index=True).rename_axis('source_fid').reset_index()
b=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='nta2020_bk_source')
print(a.source_fid.tolist()[:5],b.source_fid.tolist()[:5],a.columns.tolist(),b.columns.tolist())
print(a.dtypes.to_dict());print(b.dtypes.to_dict())
for c in [c for c in a.columns if c!='geometry']:
 x=a.set_index('source_fid').sort_index()[c].astype('string').fillna('<NULL>')
 y=b.set_index('source_fid').sort_index()[c].astype('string').fillna('<NULL>')
 neq=(x!=y).sum()
 if neq:print(c,neq,x.head(1).tolist(),y.head(1).tolist())
print('geometry equals exact all',all(x.equals_exact(y,0) for x,y in zip(a.sort_values('source_fid').geometry,b.sort_values('source_fid').geometry)))