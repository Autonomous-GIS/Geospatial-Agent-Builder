import geopandas as gpd, pandas as pd, numpy as np, os
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':str})
t['GEOID']=t.GEOID.astype(str); a.GEOID=a.GEOID.str.zfill(11)
t=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')].merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left')
t['poverty_pct']=100*t.below_poverty_est/t.poverty_universe_est
p='EPSG:32610'; t=t.to_crs(p); r=r.to_crs(p)
bounds=t.geometry.total_bounds; pad=1100
r=r.cx[bounds[0]-pad:bounds[2]+pad,bounds[1]-pad:bounds[3]+pad].copy().reset_index(drop=True)
print('n tract',len(t),'acs missing',t.poverty_pct.isna().sum(),'roads subset',len(r))
idx=r.sindex; out=[]
for _,row in t.iterrows():
 g=row.geometry; ring=g.buffer(1000).difference(g)
 ids=np.unique(np.r_[idx.query(g,predicate='intersects'),idx.query(ring,predicate='intersects')])
 roads=r.iloc[ids]
 within=roads.geometry.intersection(g).length.sum(); outside=roads.geometry.intersection(ring).length.sum()
 out.append((within/(g.area/1e6),outside/(ring.area/1e6)))
t['within_km_per_km2']=[x[0] for x in out];t['nearby_km_per_km2']=[x[1] for x in out]
print(t[['poverty_pct','within_km_per_km2','nearby_km_per_km2']].describe().round(3).to_string())
for c in ['within_km_per_km2','nearby_km_per_km2']:
 print(c,'pearson',t.poverty_pct.corr(t[c]),'spearman',t.poverty_pct.corr(t[c],method='spearman'), 'slope',np.polyfit(t.poverty_pct,t[c],1)[0]*10)
print('paired road correlation',t.within_km_per_km2.corr(t.nearby_km_per_km2))