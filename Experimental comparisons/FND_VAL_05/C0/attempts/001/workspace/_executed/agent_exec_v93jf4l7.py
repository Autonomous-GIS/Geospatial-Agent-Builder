import pandas as pd, geopandas as gpd,numpy as np,os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); g=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv')
kg=g[g.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); ac=a[a.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); pop=ac.total_population_est.to_numpy()
t=gpd.GeoDataFrame(kg,geometry=gpd.points_from_xy(kg.INTPTLON.astype(float),kg.INTPTLAT.astype(float)),crs=4326).to_crs(32610); tc=np.c_[t.geometry.x,t.geometry.y]
wa=h[(h.state=='WA')&(h.status=='OPEN')].copy(); fp=gpd.GeoDataFrame(wa,geometry=gpd.points_from_xy(wa.longitude,wa.latitude),crs=4326).to_crs(32610); xy=np.c_[fp.geometry.x,fp.geometry.y]; dist=np.sqrt(((tc[:,None,:]-xy[None,:,:])**2).sum(2))/1609.344; d=dist.min(1); print('WA all open',len(wa),'med max',np.median(d),d.max());
for th in (5,10):
 m=d>th; print(th,m.sum(),pop[m].sum(),pop[m].sum()/pop.sum()*100)
ix=np.argsort(d)[-8:][::-1]; print([(kg.GEOID.iloc[i],d[i],wa.iloc[dist[i].argmin()].county) for i in ix]);
