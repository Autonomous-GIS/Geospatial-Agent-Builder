import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
from pyproj import Geod
base=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(base/'tracts_az.gpkg'); h=pd.read_csv(base/'hospitals.csv')
p=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy(); openaz=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
hg=gpd.GeoDataFrame(openaz,geometry=gpd.points_from_xy(openaz.longitude,openaz.latitude),crs='EPSG:4326')
pg=gpd.GeoDataFrame(p,geometry='geometry',crs='EPSG:4326')
join=gpd.sjoin(hg,pg[['GEOID','geometry']],how='left',predicate='within')
counts=join.dropna(subset=['GEOID']).groupby('GEOID').size().reindex(p.GEOID,fill_value=0)
inter=gpd.sjoin(hg,pg[['GEOID','geometry']],how='inner',predicate='intersects')
within_pairs=set(zip(join.dropna(subset=['GEOID']).hospital_id,join.dropna(subset=['GEOID']).GEOID))
inter_pairs=set(zip(inter.hospital_id,inter.GEOID))
boundary_pairs=inter_pairs-within_pairs
print('matched within',len(within_pairs),'intersects',len(inter_pairs),'boundary pairs',boundary_pairs)
print('internal by tract',counts[counts>0].to_dict())
# geodesic
geod=Geod(ellps='WGS84'); lat=p.INTPTLAT.astype(float).to_numpy(); lon=p.INTPTLON.astype(float).to_numpy()
hlat=openaz.latitude.to_numpy(); hlon=openaz.longitude.to_numpy()
d=np.zeros((len(p),len(openaz)))
for i in range(len(p)):
 _,_,d[i]=geod.inv(np.full(len(openaz),lon[i]),np.full(len(openaz),lat[i]),hlon,hlat)
idx=d.argmin(axis=1)
p['open_hospital_count']=p.GEOID.map(counts).astype(int).to_numpy()
p['nearest_hospital_id']=openaz.hospital_id.to_numpy()[idx]
p['nearest_hospital_name']=openaz.name.to_numpy()[idx]
p['nearest_distance_km']=d.min(axis=1)/1000
p['no_internal_within_10km']=(p.open_hospital_count.eq(0)&p.nearest_distance_km.le(10))
print('dist stats km',p.nearest_distance_km.describe().round(3).to_dict())
print('counts',p.open_hospital_count.value_counts().sort_index().to_dict())
print('no internal',sum(p.open_hospital_count==0),'within10',sum(p.nearest_distance_km<=10),'highlight',int(p.no_internal_within_10km.sum()))
print(p.loc[p.no_internal_within_10km,['GEOID','nearest_hospital_id','nearest_hospital_name','nearest_distance_km']].sort_values('nearest_distance_km').to_string(index=False))
