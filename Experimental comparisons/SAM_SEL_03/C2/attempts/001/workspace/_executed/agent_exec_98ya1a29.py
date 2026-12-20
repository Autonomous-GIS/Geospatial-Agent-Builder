import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
from pyproj import Geod
from shapely.geometry import Point
base=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(base/'tracts_az.gpkg')
h=pd.read_csv(base/'hospitals.csv')
p=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
openaz=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
openaz['geometry']=gpd.points_from_xy(openaz.longitude,openaz.latitude)
hg=gpd.GeoDataFrame(openaz,geometry='geometry',crs='EPSG:4326')
pg=gpd.GeoDataFrame(p,geometry='geometry',crs='EPSG:4326')
# location count; within only and boundaries captured separately
join=gpd.sjoin(hg,pg[['GEOID','geometry']],how='left',predicate='within')
counts=join.groupby('GEOID').size().reindex(p.GEOID,fill_value=0)
# join left includes hospital rows without tract, so actually reindex count is correct but counts grouping rows
print('internal hospital matches',join.GEOID.notna().sum(),'unique hospital',join.loc[join.GEOID.notna(),'hospital_id'].nunique(),'tracts with',sum(counts>0),'max count',counts.max())
print('unmatched across openAZ',join.GEOID.isna().sum())
# boundary intersects count
inter=gpd.sjoin(hg,pg[['GEOID','geometry']],how='left',predicate='intersects')
bound=inter[inter.GEOID.notna() & ~inter.apply(lambda r: pg.loc[pg.GEOID==r.GEOID,'geometry'].iloc[0].contains(r.geometry),axis=1)]
print('intersects rows',inter.GEOID.notna().sum(),'boundary only',len(bound))
print('boundary IDs',bound[['hospital_id','name','latitude','longitude','GEOID']].head(20).to_string(index=False))
# nearest geodesic to tract internal point
geod=Geod(ellps='WGS84')
lat=p.INTPTLAT.astype(float).to_numpy(); lon=p.INTPTLON.astype(float).to_numpy()
hlat=openaz.latitude.to_numpy(); hlon=openaz.longitude.to_numpy()
d=np.empty((len(p),len(openaz)))
for i in range(len(p)):
 _,_,m=geod.inv(np.full(len(openaz),lon[i]),np.full(len(openaz),lat[i]),hlon,hlat)
 d[i]=m
arg=d.argmin(axis=1)
p['open_hospital_count']=p.GEOID.map(counts).astype(int)
p['nearest_hospital_id']=openaz.hospital_id.to_numpy()[arg]
p['nearest_hospital_name']=openaz.name.to_numpy()[arg]
p['nearest_distance_m']=d.min(axis=1)
p['nearest_distance_km']=p.nearest_distance_m/1000
p['no_internal_within_10km']=(p.open_hospital_count==0)&(p.nearest_distance_km<=10)
print('distance summary km',p.nearest_distance_km.describe().to_dict())
print('internal counts values',p.open_hospital_count.value_counts().sort_index().to_dict())
print('highlight count',p.no_internal_within_10km.sum())
print(p.loc[p.no_internal_within_10km,['GEOID','open_hospital_count','nearest_hospital_id','nearest_hospital_name','nearest_distance_km']].sort_values('nearest_distance_km').to_string(index=False))
print('tracts with no internal',sum(p.open_hospital_count==0),'nearest under 10',sum(p.nearest_distance_km<=10),'missing?')