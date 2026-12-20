import os, json, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE'];x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
for b in ['Brooklyn','Queens']:
 g=x[x.boroname.eq(b)].copy(); pop=gpd.read_file(os.path.join(D,'nta_population_'+b.lower()+'.gpkg'))
 m=g[['nta2020','total_population_estimate','geometry']].merge(pop[['nta2020','total_population_estimate','geometry']],on='nta2020',suffixes=('_park','_pop'),how='outer',indicator=True)
 both=m[m['_merge']=='both']
 same=sum(a.equals(b) for a,b in zip(both.geometry_park,both.geometry_pop))
 res=g[pd.to_numeric(g.total_population_estimate)>=100]
 print(b,'join',m['_merge'].value_counts().to_dict(),'same geometry',same,'/',len(both),'population matches',int((both.total_population_estimate_park.fillna(-999)==both.total_population_estimate_pop.fillna(-999)).sum()),'valid geom',int(g.geometry.is_valid.sum()),'fraction null',g.park_property_fraction.isna().sum(),'negative park m2',(pd.to_numeric(g.park_property_m2)<0).sum(),'fraction min max',pd.to_numeric(g.park_property_fraction).min(),pd.to_numeric(g.park_property_fraction).max(),'screen',len(res),int((res.park_property_fraction<.05).sum()),'median %',res.park_property_fraction.median()*100)
z=x[x.boroname.isin(['Brooklyn','Queens'])].copy(); z['implied']=pd.to_numeric(z.park_property_m2)/pd.to_numeric(z.park_property_fraction).replace(0,np.nan);z['shape_area']=pd.to_numeric(z.shape_area);z['ratio']=z.implied/z.shape_area
print('implied area / shape_area quantiles',z.ratio.quantile([0,.05,.5,.95,1]).to_dict())
print('all park data semantics',x.park_data_semantics.dropna().unique()[:5])