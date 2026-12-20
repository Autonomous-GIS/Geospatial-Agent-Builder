import os, geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import Point
from shapely.ops import polylabel
from pyproj import Geod
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
tracts=tracts.loc[tracts.COUNTYFP.astype(str).str.zfill(3)=='013'].copy().reset_index(drop=True)
h=pd.read_csv(os.path.join(base,'hospitals.csv'))
# Use operating facilities across Arizona so county borders do not truncate the candidate set.
h=h[(h.state=='AZ') & (h.status=='OPEN')].copy()
# Validate coordinates
h=h[h.latitude.between(-90,90)&h.longitude.between(-180,180)&h.latitude.notna()&h.longitude.notna()].reset_index(drop=True)
work_crs='EPSG:26912'
work=tracts.to_crs(work_crs)
print('tracts',len(work),'invalid',sum(~work.geometry.is_valid),'empty',sum(work.geometry.is_empty),'facilities',len(h),'types',h.type.value_counts().to_dict())
# Geometries in working projected CRS
locs={}
locs['centroid']=work.geometry.centroid
locs['point_on_surface']=work.geometry.representative_point()
locs['polylabel_50m']=work.geometry.map(lambda p: polylabel(p,tolerance=50.0))
# Census official internal point coordinates supplied in tract attributes
locs['census_internal_point']=gpd.GeoSeries([Point(float(lon),float(lat)) for lon,lat in zip(tracts.INTPTLON,tracts.INTPTLAT)],crs='EPSG:4326').to_crs(work_crs)
for name,series in locs.items():
    print(name,'covered',sum(poly.covers(pt) for poly,pt in zip(work.geometry,series)),'missing',series.isna().sum())
# Distances: ellipsoidal geodesic in meters, vectorized pairwise to each facility
geod=Geod(ellps='WGS84')
hlon=h.longitude.to_numpy(float); hlat=h.latitude.to_numpy(float)
rows=[]
for name,ser in locs.items():
    pts=gpd.GeoSeries(ser,crs=work_crs).to_crs('EPSG:4326')
    lon=np.array([p.x for p in pts]); lat=np.array([p.y for p in pts])
    # rows tract, cols facilities
    az1,az2,dist=geod.inv(lon[:,None],lat[:,None],hlon[None,:],hlat[None,:])
    ix=dist.argmin(axis=1); d=dist[np.arange(len(ix)),ix]/1000
    rows.append((name,pts,ix,d))
print('distance sets',[(n,float(np.min(d)),float(np.max(d))) for n,p,i,d in rows])