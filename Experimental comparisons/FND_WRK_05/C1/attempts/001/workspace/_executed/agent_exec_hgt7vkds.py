import pandas as pd, geopandas as gpd, os
from shapely.geometry import Point
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(D/'hospitals.csv',low_memory=False)
target={'Maricopa':'04013','Pinal':'04021','Pima':'04019'}
c=gpd.read_file(D/'counties.geojson'); c=c[c.GEOID.astype(str).str.zfill(5).isin(target.values())]
sub=h[h.county.isin(target)].copy()
pts=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs='EPSG:4326')
for name,geoid in target.items():
 p=pts[pts.county.eq(name)]; poly=c[c.GEOID.astype(str).str.zfill(5).eq(geoid)].geometry.iloc[0]
 within=p.geometry.map(poly.covers)
 print(name,'all records',len(p),'coords within claimed county',int(within.sum()),'outside',int((~within).sum()),'outside names',p.loc[~within,['hospital_id','status','latitude','longitude']].head(5).to_dict('records'))
# IDs / geometry dupes in clipped target roads
r=gpd.read_file(D/'roads_az.gpkg',layer='roads',columns=['LINEARID','county_geoid'])
for _,row in c.iterrows():
 clipped=gpd.clip(r.iloc[r.sindex.query(row.geometry,predicate='intersects')],gpd.GeoDataFrame(geometry=[row.geometry],crs=c.crs))
 print(row.GEOID,'id duplicate rows',clipped.LINEARID.duplicated().sum(),'unique id',clipped.LINEARID.nunique(),'geom duplicates',clipped.geometry.to_wkb().duplicated().sum())
