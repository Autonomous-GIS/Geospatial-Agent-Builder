import os, pandas as pd, numpy as np, geopandas as gpd
from pathlib import Path
from shapely import wkt
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
# describe WKT types, malformed, blanks
valid=[]; errs=[]
for i,s in enumerate(df.geometry):
 try: valid.append((i,wkt.loads(s) if pd.notna(s) else None))
 except Exception as e: errs.append((i,str(e)))
print('parse errors',len(errs),errs[:3], 'null',sum(x is None for _,x in valid))
pts=[(i,x) for i,x in valid if x is not None]
print('types',pd.Series([x.geom_type for i,x in pts]).value_counts().to_dict())
print('first geometries',[(df.uid.iloc[i],x.wkt[:100],x.bounds) for i,x in pts[:3]])
# coordinate consistency
trans=Transformer.from_crs(2263,4326,always_xy=True)
diffs=[]; badbounds=[]; zero_lat=(df.latitude==0).sum(); zero_lon=(df.longitude==0).sum()
for i,geom in pts:
 x,y=geom.x,geom.y; lon,lat=trans.transform(x,y)
 if df.latitude.iloc[i] != 0 and df.longitude.iloc[i] != 0:
  diffs.append((abs(lat-df.latitude.iloc[i]),abs(lon-df.longitude.iloc[i])))
print('zero lat/lon',zero_lat,zero_lon,'nonzero geom coords outside Brooklyn approximate',sum(not(-74.1<geom.x< -73.7) for _,geom in []))
if diffs: print('xy vs latlon max abs degrees',np.max(diffs,axis=0),'median',np.median(diffs,axis=0),'within 1e-6',sum(max(t)<1e-6 for t in diffs),'n',len(diffs))
print('WKT XY bounds',min(x.bounds[0] for i,x in pts),min(x.bounds[1] for i,x in pts),max(x.bounds[2] for i,x in pts),max(x.bounds[3] for i,x in pts))
print('zero x/y',sum(df.xcoord.astype(str).str.replace(',','',regex=False).str.strip().eq('0')),sum(df.ycoord.astype(str).str.replace(',','',regex=False).str.strip().eq('0')))
