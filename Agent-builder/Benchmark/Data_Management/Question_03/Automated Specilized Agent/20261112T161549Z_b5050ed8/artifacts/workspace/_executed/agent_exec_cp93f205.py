import os,pandas as pd,geopandas as gpd
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);f=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False);p=gpd.read_file(D/'nta_brooklyn.gpkg')
v=f.geometry.notna();g=gpd.GeoDataFrame(f.loc[v,['uid','nta2020']].copy(),geometry=f.loc[v,'geometry'].map(wkt.loads),crs=2263);p=p.to_crs(2263)
within=gpd.sjoin(g,p[['nta2020','geometry']],predicate='within',how='left')
inter=gpd.sjoin(g,p[['nta2020','geometry']],predicate='intersects',how='left')
print('within no match',within.nta2020_right.isna().sum(),'intersects no match',inter.nta2020_right.isna().sum(),'multi intersect',inter.index.value_counts().gt(1).sum())
idx=within[within.nta2020_right.isna()].index
print('within unmatched intersects matched',inter.loc[idx,'nta2020_right'].notna().sum())
