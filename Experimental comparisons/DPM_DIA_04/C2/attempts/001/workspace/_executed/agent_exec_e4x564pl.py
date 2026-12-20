import geopandas as gpd, pandas as pd, os, time
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); path=base/'roads_pa.gpkg'; counties=gpd.read_file(base/'counties.geojson'); poly=counties.loc[counties.GEOID.eq('42027'),'geometry'].iloc[0]
t=time.time(); allr=gpd.read_file(path,layer='roads')
print('loaded',len(allr),'sec',round(time.time()-t,1))
print('LINEARID dtype',allr.LINEARID.dtype,'missing',allr.LINEARID.isna().sum(),'unique',allr.LINEARID.nunique(dropna=True),'duplicates rows',allr.LINEARID.duplicated(keep=False).sum())
dup=allr.loc[allr.LINEARID.duplicated(keep=False)].copy()
print('duplicate groups',dup.LINEARID.nunique(),'records',len(dup))
print('target IDs appearing in duplicate groups',dup.LINEARID.isin(set(allr.loc[allr.geometry.intersects(poly),'LINEARID'])).sum())
print('dup sample')
print(dup.drop(columns='geometry').head(15).to_string(index=False))