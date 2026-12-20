import pandas as pd, geopandas as gpd,numpy as np,os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); g=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv'); g['GEOID']=g.GEOID.astype(str).str.zfill(11);a['GEOID']=a.GEOID.astype(str).str.zfill(11);kg=g[g.GEOID.str.startswith('53033')].merge(a[['GEOID','total_population_est']],on='GEOID');pop=kg.total_population_est.to_numpy()
t=gpd.GeoDataFrame(kg,geometry=gpd.points_from_xy(kg.INTPTLON.astype(float),kg.INTPTLAT.astype(float)),crs=4326).to_crs(32610);tc=np.c_[t.geometry.x,t.geometry.y]
for scope,sub in [('county',h[(h.state=='WA')&(h.county_fips.astype(str).str.zfill(5)=='53033')&(h.status=='OPEN')]),('WA',h[(h.state=='WA')&(h.status=='OPEN')])]:
 fp=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs=4326).to_crs(32610);xy=np.c_[fp.geometry.x,fp.geometry.y]; dd=np.sqrt(((tc[:,None,:]-xy[None,:,:])**2).sum(2))/1609.344;d=dd.min(1);print(scope)
 for th in (5,10):
  m=d>th;print(th,m.sum(),pop[m].sum(),pop[m].sum()/pop.sum()*100)
