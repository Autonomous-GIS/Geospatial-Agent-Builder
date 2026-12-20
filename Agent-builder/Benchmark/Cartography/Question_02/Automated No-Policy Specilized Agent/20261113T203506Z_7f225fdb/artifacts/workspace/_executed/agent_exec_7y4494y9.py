import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR'];g=gpd.read_file(D+'/park_property_area_nta.gpkg')
for b,d in g[g.boroname.isin(['Brooklyn','Queens'])].groupby('boroname'):
 print('\n'+b)
 for _,r in d.sort_values('park_property_fraction').head(15).iterrows():
  print(r.nta2020, r.ntaname, '%.3f%%'%(r.park_property_fraction*100), 'pop=',r.total_population_estimate,'park_m2=',round(r.park_property_m2))
 print('population valid', d.total_population_estimate.notna().sum(),'of',len(d))
 print('bins', {lab:int(n) for lab,n in [('zero',(d.park_property_fraction==0).sum()),('<1%',(d.park_property_fraction<.01).sum()),('1-3%',((d.park_property_fraction>=.01)&(d.park_property_fraction<.03)).sum()),('3-10%',((d.park_property_fraction>=.03)&(d.park_property_fraction<.1)).sum()),('10%+',(d.park_property_fraction>=.1).sum())]})
try:
 x=g.to_crs('EPSG:2263'); print('projected',x.total_bounds)
except Exception as e: print('projection failed',repr(e))