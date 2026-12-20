import geopandas as gpd, pandas as pd, os, time
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); roads=base/'roads_pa.gpkg'; counties=gpd.read_file(base/'counties.geojson')
centre=counties.loc[counties['GEOID'].eq('42027')]
poly=centre.geometry.iloc[0]
print('Centre',centre[['GEOID','NAME']].to_dict('records'), 'valid',poly.is_valid,'bounds',poly.bounds)
t=time.time()
r=gpd.read_file(roads,layer='roads',bbox=poly.bounds)
print('bbox rows',len(r),'elapsed',round(time.time()-t,2),'crs',r.crs)
t=time.time(); hits=r.loc[r.geometry.intersects(poly)].copy()
print('exact hits',len(hits),'elapsed',round(time.time()-t,2))
print(hits.head(4).drop(columns='geometry').to_string(index=False))
print('null ids',hits.LINEARID.isna().sum(),'blank',hits.LINEARID.fillna('').str.strip().eq('').sum(),'unique',hits.LINEARID.nunique(dropna=True))
