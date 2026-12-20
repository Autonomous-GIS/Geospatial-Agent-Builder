import os,pandas as pd,geopandas as gpd
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False); p=gpd.read_file(D/'nta_brooklyn.gpkg')
v=f.geometry.notna(); pts=gpd.GeoDataFrame(f.loc[v,['uid','nta2020']].copy(),geometry=f.loc[v,'geometry'].map(wkt.loads),crs=2263).to_crs(p.crs)
j=gpd.sjoin(pts,p[['nta2020','ntaname','geometry']],how='left',predicate='within')
print(j.columns.tolist()); print(j.filter(like='nta2020').head())
left='nta2020_left'; right='nta2020_right'
mismatch=(j[left].astype('string')!=j[right].astype('string')) & j[right].notna()
print('join rows/unmatched/multi/mismatch',len(j),j[right].isna().sum(),j.index.value_counts().gt(1).sum(),mismatch.sum())
print('mismatch pairs',j.loc[mismatch,[left,right]].value_counts().head(15).to_dict())
print('unmatched codes',j.loc[j[right].isna(),left].value_counts(dropna=False).head(20).to_dict())
print('source missing locations all coords zeros?',f.loc[~v,['latitude','longitude','xcoord','ycoord']].nunique(dropna=False).to_dict())
