import os, json, geopandas as gpd, pandas as pd, numpy as np
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
# Verify generated artifacts / CSVs
p=os.path.join(D,'park_property_area_nta.gpkg'); x=gpd.read_file(p)
csv=pd.read_csv(os.path.join(W,'park_property_coverage_by_neighborhood.csv'))
print('artifacts',[(f,os.path.getsize(os.path.join(W,f))) for f in ['park_property_coverage_brooklyn_queens.png','park_property_coverage_brooklyn_queens.pdf','park_property_coverage_by_neighborhood.csv','skill_task_state.json']])
print('CSV rows',len(csv),'unique NTA',csv.nta2020.nunique(),'borough counts',csv.boroname.value_counts().to_dict(),'columns',csv.columns.tolist())
print('share pct derived max abs error',np.max(np.abs(csv.park_property_share_pct - pd.to_numeric(x[x.boroname.isin(['Brooklyn','Queens'])].set_index('nta2020').loc[csv.nta2020].park_property_fraction.values)*100)))
# reconcile source geometry with population files and unique NTA, range, positivity, no null
for b in ['Brooklyn','Queens']:
 g=x[x.boroname.eq(b)].copy(); pop=gpd.read_file(os.path.join(D,'nta_population_'+b.lower()+'.gpkg'))
 m=g[['nta2020','total_population_estimate','geometry']].merge(pop[['nta2020','total_population_estimate','geometry']],on='nta2020',suffixes=('_park','_pop'),how='outer',indicator=True)
 samegeom=0; maxarea_diff=0
 for r in m.itertuples():
  if r._merge=='both':
   samegeom += r.geometry_park.equals(r.geometry_pop)
 print(b,'join',m._merge.value_counts().to_dict(),'same exact geometries',samegeom,'/',len(m),'coverage null',g.park_property_fraction.isna().sum(),'negative park m2',(pd.to_numeric(g.park_property_m2)<0).sum(),'fraction min/max',pd.to_numeric(g.park_property_fraction).min(),pd.to_numeric(g.park_property_fraction).max())
 # class counts and bottom count independent recompute
 f=pd.to_numeric(g.park_property_fraction); res=g[pd.to_numeric(g.total_population_estimate)>=100]
 print('  >=100 residents',len(res),'below5%',(pd.to_numeric(res.park_property_fraction)<.05).sum(),'below1%',(pd.to_numeric(res.park_property_fraction)<.01).sum(),'median share pct',res.park_property_fraction.median()*100)
# fraction and area consistency inspect denominator factor using shape_area
z=x[x.boroname.isin(['Brooklyn','Queens'])].copy()
z['area_denom_implied']=pd.to_numeric(z.park_property_m2)/pd.to_numeric(z.park_property_fraction).replace(0,np.nan)
z['shape_area_sqft']=pd.to_numeric(z.shape_area)
z['ratio_denom_shape_area']=z.area_denom_implied/z.shape_area_sqft
print('implied denom / shape_area stats',z.ratio_denom_shape_area.describe(percentiles=[.05,.5,.95]).to_dict())
print('state validation',json.load(open(os.path.join(W,'skill_task_state.json')))['validation_gates'])