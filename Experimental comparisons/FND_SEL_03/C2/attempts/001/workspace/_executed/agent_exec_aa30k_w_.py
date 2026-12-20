# Additional validation and sensitivity using the same inputs/projection/method
import os, pathlib, json, math
import pandas as pd, geopandas as gpd
from shapely.ops import unary_union
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
CRS='EPSG:32618'; QS=64
tr=gpd.read_file(b/'tracts_pa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
a=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); a['GEOID']=a.GEOID.str.zfill(11)
tr=tr.merge(a[['GEOID','total_population_est']],on='GEOID',validate='one_to_one')
co=gpd.read_file(b/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5); ctr=co[co.GEOID.eq('42027')].to_crs(CRS).geometry.iloc[0]
ct=tr[tr.GEOID.str.startswith('42027')].to_crs(CRS)
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string','county_fips':'string'}); h=h[h.status.eq('OPEN')].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326').to_crs(CRS)
sel=hg[hg.geometry.distance(ctr)<=10000].copy()
tract_union=unary_union(list(ct.geometry))
print('tract/county symmetric diff km2',tract_union.symmetric_difference(ctr).area/1e6,'uncovered county area km2',ctr.difference(tract_union).area/1e6)
# Radius sensitivities, point estimate and polygon-support bounds
for radius in (5000,10000,15000):
 u=unary_union([g.buffer(radius,quad_segs=QS) for g in sel.geometry]); cov=u.intersection(ctr)
 vals=[]
 for row in ct.itertuples():
  inter=row.geometry.intersection(cov); area=inter.area; src=row.geometry.area; p=float(row.total_population_est)
  vals.append((p*area/src, p if row.geometry.difference(cov).area<=1 else 0, p if area>1 else 0))
 print(radius,tuple(sum(x[i] for x in vals) for i in range(3)))
# Buffer approximation area relative to analytic circle for standalone point
print('circle relative area shortfall',1-math.sin(math.pi/(2*QS))/(math.pi/(2*QS)))
# CRS known-pair distance compare with geodesic for hospital point and Centre centroid
from pyproj import Geod
geo=Geod(ellps='WGS84'); center=ctr.centroid
center_ll=gpd.GeoSeries([center],crs=CRS).to_crs('EPSG:4326').iloc[0]
pt=sel.geometry.iloc[0]; pt_ll=gpd.GeoSeries([pt],crs=CRS).to_crs('EPSG:4326').iloc[0]
_,_,geod_m=geo.inv(center_ll.x,center_ll.y,pt_ll.x,pt_ll.y)
print('center to selected point projected/geodesic m',center.distance(pt),geod_m)
