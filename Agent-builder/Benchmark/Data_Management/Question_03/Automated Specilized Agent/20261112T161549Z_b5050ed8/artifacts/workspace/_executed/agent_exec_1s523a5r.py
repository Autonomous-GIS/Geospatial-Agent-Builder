import os,pandas as pd,geopandas as gpd
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False); p=gpd.read_file(D/'nta_brooklyn.gpkg')
v=f.geometry.notna(); points=gpd.GeoDataFrame(f.loc[v,['uid','facname','nta2020','nta2010']].copy(),geometry=f.loc[v,'geometry'].map(wkt.loads),crs=2263)
p2263=p.to_crs(2263)
j=gpd.sjoin(points,p2263[['nta2020','ntaname','geometry']],how='left',predicate='within')
left='nta2020_left'; right='nta2020_right'
print('assigned missing mismatch',j[right].isna().sum(),(((j[left].astype('string')!=j[right].astype('string')) & j[right].notna())).sum())
mis=j[(j[right].notna())&(j[left].astype('string')!=j[right].astype('string'))]
print('mismatches:')
print(mis[['uid','facname','nta2020_left','nta2020_right','ntaname']].to_string(index=False))
un=j[j[right].isna()]
print('unmatched source codes',un[left].value_counts(dropna=False).to_dict())
print('unmatched samples')
print(un[['uid','facname','nta2020_left','nta2010']].head(15).to_string(index=False))
