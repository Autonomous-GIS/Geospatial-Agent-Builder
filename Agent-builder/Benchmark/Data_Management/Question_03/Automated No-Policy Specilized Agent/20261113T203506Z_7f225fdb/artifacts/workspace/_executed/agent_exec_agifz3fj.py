import os, geopandas as gpd, pandas as pd, numpy as np
from shapely import wkt
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(D+'/facilities_brooklyn.csv',low_memory=False)
nta=gpd.read_file(D+'/nta_brooklyn.gpkg')
pts=[]
for i,s in enumerate(df.geometry):
 if pd.notna(s):
  p=wkt.loads(s); pts.append({'row':i,'uid':df.uid[i],'nta_src':df.nta2020[i],'geometry':p})
p=gpd.GeoDataFrame(pts,geometry='geometry',crs='EPSG:2263').to_crs('EPSG:4326')
# select NTA only simple cols; spatial join using within and intersects to see boundary candidates
n=nta[['nta2020','ntaname','geometry']].copy()
joined=gpd.sjoin(p,n,how='left',predicate='within')
print('point count',len(p),'within joined',len(joined),'unmatched',joined.nta2020_right.isna().sum())
print('source null among points',p.nta_src.isna().sum())
valid=joined[joined.nta2020_right.notna()]
print('match', (valid.nta_src==valid.nta2020_right).sum(),'mismatch',(valid.nta_src!=valid.nta2020_right).sum())
print('mismatches',valid.loc[valid.nta_src!=valid.nta2020_right,['uid','nta_src','nta2020_right','ntaname']].head(20).to_string(index=False))
print('unmatched ids',joined[joined.nta2020_right.isna()][['uid','nta_src']].head(20).to_dict('records'))
print('possible boundary intersects additional',len(gpd.sjoin(p,n,how='left',predicate='intersects')))
print('source NTA distinct',df.nta2020.value_counts(dropna=False).head().to_dict())
