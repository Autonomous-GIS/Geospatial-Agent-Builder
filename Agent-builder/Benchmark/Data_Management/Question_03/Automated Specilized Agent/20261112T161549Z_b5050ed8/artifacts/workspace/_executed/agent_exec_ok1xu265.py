import os,pandas as pd,numpy as np,geopandas as gpd
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
poly=gpd.read_file(D/'nta_brooklyn.gpkg')
pts=gpd.GeoDataFrame(f[['uid','nta2020']].copy(),geometry=f.geometry.map(wkt.loads),crs='EPSG:2263').to_crs(poly.crs)
print('bad geometry strings',f.geometry.isna().sum(), 'points empty',pts.geometry.is_empty.sum(),'valid',pts.geometry.is_valid.all())
print('extent',pts.total_bounds,'NTA bounds',poly.total_bounds)
print('spatial join within')
j=gpd.sjoin(pts,poly[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('joined rows',len(j),'assigned',j.index.unique().size,'unmatched',j.nta2020_right.isna().sum() if 'nta2020_right' in j else j.filter(like='nta2020').isna().sum())
print(j.columns.tolist())
print('matches',len(j), 'multi',j.index.value_counts().gt(1).sum())
# ascertain actual right join col
print(j.filter(regex='nta2020').head())
if 'nta2020_right' in j:
 print('mismatch',((j.nta2020.astype(str)!=j.nta2020_right.astype(str)) & j.nta2020_right.notna()).sum())
 print('mismatch pairs',j.loc[(j.nta2020.astype(str)!=j.nta2020_right.astype(str)) & j.nta2020_right.notna(),['nta2020','nta2020_right']].value_counts().head(10).to_dict())
print('attribute summary categories')
for c in ['facgroup','facdomain','factype','servarea','overlevel','captype']:
 print(c,'distinct',f[c].nunique(dropna=True),'top',f[c].value_counts(dropna=False).head(5).to_dict())
