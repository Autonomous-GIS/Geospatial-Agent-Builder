import geopandas as gpd, pandas as pd, os, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);
r=gpd.read_file(D/'roads_az.gpkg',layer='roads',columns=['LINEARID','county_geoid'])
c=gpd.read_file(D/'counties.geojson')
c=c[c.GEOID.astype(str).str.zfill(5).isin(['04013','04021','04019'])].copy()
# spatial index query in source CRS, then clip independently and measure projected
sidx=r.sindex
for _,row in c.iterrows():
 cand=sidx.query(row.geometry, predicate='intersects')
 sub=r.iloc[cand]
 clipped=gpd.clip(sub, gpd.GeoDataFrame(geometry=[row.geometry],crs=c.crs))
 lengths=clipped.to_crs('EPSG:26912').geometry.length.sum()/1000
 area=gpd.GeoSeries([row.geometry],crs=c.crs).to_crs('EPSG:26912').area.iloc[0]/1e6
 print(row.NAME,'candidate',len(cand),'clipped features',len(clipped),'km',lengths,'area',area,'county geoid mismatch', (sub.county_geoid != row.GEOID).sum())
