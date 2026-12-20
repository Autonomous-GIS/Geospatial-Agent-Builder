import pandas as pd, geopandas as gpd, numpy as np, os
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv'); h=pd.read_csv(D+'/hospitals.csv')
kg=g[g.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); kg['GEOID']=kg.GEOID.astype(str).str.zfill(11)
ac=a[a.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); ac['GEOID']=ac.GEOID.astype(str).str.zfill(11)
kg=kg.merge(ac[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one'); print('missing pop',kg.total_population_est.isna().sum(), 'total',kg.total_population_est.sum())
ko=h[(h.state=='WA')&(h.county_fips.astype(str).str.zfill(5)=='53033')&(h.status=='OPEN')].copy()
# project and nearest
pts=gpd.GeoDataFrame(ko,geometry=gpd.points_from_xy(ko.longitude,ko.latitude),crs=4326).to_crs(32610)
tractpts=gpd.GeoDataFrame(kg,geometry=gpd.points_from_xy(kg.INTPTLON.astype(float),kg.INTPTLAT.astype(float)),crs=4326).to_crs(32610)
coords=np.array([(p.x,p.y) for p in pts.geometry]); tc=np.array([(p.x,p.y) for p in tractpts.geometry]); ds=np.sqrt(((tc[:,None,:]-coords[None,:,:])**2).sum(axis=2))/1609.344
idx=ds.argmin(axis=1); tractpts['nearest_mi']=ds.min(axis=1); tractpts['nearest_id']=ko.iloc[idx].hospital_id.astype(str).values; tractpts['nearest_name']=ko.iloc[idx].name.values; tractpts['nearest_type']=ko.iloc[idx].type.values
pop=tractpts.total_population_est.to_numpy(); dist=tractpts.nearest_mi.to_numpy()
for threshold in [5,10,15,20,25,30]:
 m=dist>threshold; print('>',threshold,'tract',m.sum(), 'pct',round(100*m.mean(),2),'pop',round(pop[m].sum()), 'poppct',round(100*pop[m].sum()/pop.sum(),2))
print('dist quant',np.quantile(dist,[0,.25,.5,.75,.9,.95,.99,1]))
print('pop-weighted quantile')
for q in [.5,.75,.9,.95]: print(q,np.interp(q,np.cumsum(np.sort(pop[np.argsort(dist)])/pop.sum()),np.sort(dist)))
print(tractpts.sort_values('nearest_mi',ascending=False)[['GEOID','NAMELSAD','total_population_est','nearest_mi','nearest_name','nearest_type','INTPTLAT','INTPTLON']].head(20).to_string(index=False))
