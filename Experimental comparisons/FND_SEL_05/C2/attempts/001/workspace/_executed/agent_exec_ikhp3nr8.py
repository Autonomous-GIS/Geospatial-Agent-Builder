import geopandas as gpd,pandas as pd,os,numpy as np
b=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(b+'/tracts_wa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
king=tr[(tr.STATEFP=='53')&(tr.COUNTYFP=='033')].copy(); ac=pd.read_csv(b+'/acs_wa.csv',dtype={'GEOID':str}); ac.GEOID=ac.GEOID.str.zfill(11)
print('king tracts',len(king),'geoids',king.GEOID.nunique(),'pop join',king.GEOID.isin(ac.GEOID).sum(),'pop missing',ac[ac.GEOID.isin(king.GEOID)].total_population_est.isna().sum(),'pop sum',ac[ac.GEOID.isin(king.GEOID)].total_population_est.sum())
h=pd.read_csv(b+'/hospitals.csv'); w=h[(h.state=='WA')&(h.status=='OPEN')].copy(); print('WA open',len(w),'beds missing',w.beds.isna().sum(),'unique coords',w[['latitude','longitude']].drop_duplicates().shape[0]);
print('King bbox open outside county relevant check')
# projected analysis & metrics
king=king.to_crs(32610); king['pt']=king.geometry.representative_point();
from shapely.geometry import Point
hp=gpd.GeoDataFrame(w,geometry=gpd.points_from_xy(w.longitude,w.latitude),crs=4326).to_crs(32610)
print('outside King sites within 15km any tract',sum(king.pt.apply(lambda p: hp.geometry.distance(p).min()<=15000)))
# basic metric sample
D=np.array([[p.distance(q) for q in hp.geometry] for p in king.pt]);
for r in [5000,10000,15000]:
 cnt=(D<=r).sum(axis=1); bed=np.where(D<=r, hp.beds.to_numpy()[None,:],np.nan); known=np.nansum(bed,axis=1); unknown=np.sum((D<=r)&np.isnan(hp.beds.to_numpy()),axis=1)
 print(r,'with sites',sum(cnt>0),'median count',np.median(cnt),'range',cnt.min(),cnt.max(),'no site',sum(cnt==0),'beds sum summary',np.percentile(known,[0,25,50,75,100]),'unknown site max',unknown.max())
print('tract area km2 stats',np.percentile(king.geometry.area/1e6,[0,25,50,75,100]), 'centroid outside',sum(~king.geometry.contains(king.geometry.centroid)))
