# compute stats from same methodology, adjusted units
import geopandas as gpd,pandas as pd,numpy as np,os
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(D+'/tracts_wa.gpkg');r=gpd.read_file(D+'/roads_wa.gpkg');a=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); t['GEOID']=t.GEOID.astype(str);a.GEOID=a.GEOID.str.zfill(11)
t=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')].merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left'); t['poverty_pct']=100*t.below_poverty_est/t.poverty_universe_est
p='EPSG:32610';t=t.to_crs(p);r=r.to_crs(p);b=t.geometry.total_bounds;r=r.cx[b[0]-1100:b[2]+1100,b[1]-1100:b[3]+1100].copy().reset_index(drop=True);idx=r.sindex
vals=[]
for g in t.geometry:
 ring=g.buffer(1000).difference(g); ii=np.unique(np.r_[idx.query(g,predicate='intersects'),idx.query(ring,predicate='intersects')]); rr=r.iloc[ii]
 vals.append((rr.geometry.intersection(g).length.sum()*1e-3/(g.area/1e6),rr.geometry.intersection(ring).length.sum()*1e-3/(ring.area/1e6)))
t['within_density']=[v[0] for v in vals];t['neighbor_density']=[v[1] for v in vals]; t=t.dropna(subset=['poverty_pct'])
for c in ['within_density','neighbor_density']:
 print(c,'n',len(t),'pearson',t.poverty_pct.corr(t[c]),'spearman',t.poverty_pct.corr(t[c],method='spearman'),'slope density per 10pp',np.polyfit(t.poverty_pct,t[c],1)[0]*10,'avg',t[c].mean(),'median',t[c].median())
print('density correlation',t.within_density.corr(t.neighbor_density));print('poverty range',t.poverty_pct.min(),t.poverty_pct.max()); print('zero within',sum(t.within_density==0))