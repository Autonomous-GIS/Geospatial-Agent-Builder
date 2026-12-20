# compare sets with calculated spatial from scratch
import pandas as pd, geopandas as gpd, numpy as np, os
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv'); h=pd.read_csv(D+'/hospitals.csv')
kg=g[g.GEOID.astype(str).str.zfill(11).str.startswith('53033')].copy(); kg['GEOID']=kg.GEOID.astype(str).str.zfill(11); ac=a.copy(); ac['GEOID']=ac.GEOID.astype(str).str.zfill(11); kg=kg.merge(ac[['GEOID','total_population_est']],on='GEOID')
ko=h[(h.state=='WA')&(h.county_fips.astype(str).str.zfill(5)=='53033')&(h.status=='OPEN')]
tractpts=gpd.GeoDataFrame(kg,geometry=gpd.points_from_xy(kg.INTPTLON.astype(float),kg.INTPTLAT.astype(float)),crs=4326).to_crs(32610); tc=np.array([(p.x,p.y) for p in tractpts.geometry]);
for typ,sub in [('ALL',ko),('GENERAL_ACUTE',ko[ko.type=='GENERAL ACUTE CARE']),('ACUTE_PLUS_CA',ko[ko.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])])]:
 pp=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs=4326).to_crs(32610); xy=np.array([(p.x,p.y) for p in pp.geometry]); d=np.sqrt(((tc[:,None,:]-xy[None,:,:])**2).sum(axis=2)).min(1)/1609.344
 print(typ, len(sub), 'median',np.median(d),'max',d.max(),'p90',np.quantile(d,.9),'pop>5',kg.total_population_est[d>5].sum(),100*kg.total_population_est[d>5].sum()/kg.total_population_est.sum(),'pop>10',kg.total_population_est[d>10].sum(), 'tracts>10',sum(d>10))
 print('max tracts',[(kg.GEOID.iloc[i],round(d[i],1)) for i in np.argsort(d)[-5:][::-1]])