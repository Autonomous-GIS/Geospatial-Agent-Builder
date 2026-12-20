import os,pandas as pd,numpy as np,geopandas as gpd
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
poly=gpd.read_file(D/'nta_brooklyn.gpkg')
valid=f.geometry.notna()
pts=gpd.GeoDataFrame(f.loc[valid,['uid','nta2020']].copy(),geometry=f.loc[valid,'geometry'].map(wkt.loads),crs='EPSG:2263').to_crs(poly.crs)
print('source rows',len(f),'geometry missing',(~valid).sum(),'valid points',len(pts),'empty',pts.geometry.is_empty.sum(),'valid',pts.geometry.is_valid.all())
print('extent',pts.total_bounds,'NTA bounds',poly.total_bounds)
j=gpd.sjoin(pts,poly[['nta2020','ntaname','geometry']],how='left',predicate='within')
right='nta2020_right'
print('joined rows',len(j),'unmatched',j[right].isna().sum(),'multi-assigned',j.index.value_counts().gt(1).sum())
mismatch=(j.nta2020.astype('string')!=j[right].astype('string')) & j[right].notna()
print('source/overlay mismatches',mismatch.sum())
print('mismatch pairs',j.loc[mismatch,['nta2020',right]].value_counts().head(15).to_dict())
print('unmatched source nta codes',f.loc[~valid,'nta2020'].value_counts(dropna=False).head(8).to_dict())
print('within source NTA coverage by source code:',j.loc[j[right].isna(),'nta2020'].value_counts(dropna=False).head(15).to_dict())
print('poly count',len(poly),'duplicates nta',poly.nta2020.duplicated().sum(),'invalid',(~poly.geometry.is_valid).sum())
