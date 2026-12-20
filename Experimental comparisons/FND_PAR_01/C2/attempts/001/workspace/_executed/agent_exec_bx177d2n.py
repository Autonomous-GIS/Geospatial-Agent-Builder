import os,pathlib,pandas as pd,geopandas as gpd, matplotlib.pyplot as plt
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv',dtype={'hospital_id':str,'county_fips':str});h=h[(h.state=='TX')&(h.county=='Travis')&(h.county_fips=='48453')&(h.status=='OPEN')].copy();h[['latitude','longitude']]=h[['latitude','longitude']].astype(float)
h=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32614)
# select 23k local roads using the same WGS84 bbox
b=(h.to_crs(4326).longitude.min()-.10,h.to_crs(4326).latitude.min()-.10,h.to_crs(4326).longitude.max()+.10,h.to_crs(4326).latitude.max()+.10)
r=gpd.read_file(D/'roads_tx.gpkg',layer='roads',bbox=b).to_crs(32614)
c=gpd.read_file(D/'counties.geojson');c=c[(c.STATEFP=='48')&(c.COUNTYFP=='453')].to_crs(32614)
res=pd.read_csv(W/'hospital_road_context.csv',dtype={'hospital_id':str});h=h.merge(res[['hospital_id','1km_road_km_per_km2']],on='hospital_id')
fig,ax=plt.subplots(figsize=(9,9));r.plot(ax=ax,color='#b9c2cc',linewidth=.25);c.boundary.plot(ax=ax,color='#333333',linewidth=.8)
h.geometry.buffer(1000,quad_segs=64).boundary.plot(ax=ax,color='#3298db',linewidth=.35,alpha=.35)
h.plot(ax=ax,column='1km_road_km_per_km2',cmap='viridis',markersize=35,legend=True,edgecolor='black',linewidth=.3)
ax.set_title('Travis County: supplied road linework and OPEN hospital 1-km buffers');ax.set_axis_off();fig.tight_layout();p=W/'road_context_diagnostic.png';fig.savefig(p,dpi=160);print(p)
