import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'park_property_area_nta.gpkg')
g=gpd.read_file(p)
b=g[g.boroname.eq('Brooklyn')].copy()
b['park_pct']=b.park_property_fraction*100
b['m2_per_person']=b.park_property_m2/b.total_population_estimate
b['park_acres']=b.park_property_m2/4046.8564224
print('n',len(b),'pop',b.total_population_estimate.sum(),'area park',b.park_property_m2.sum(),'fraction', b.park_property_m2.sum()/b.shape_area.sum(), 'park per cap',b.park_property_m2.sum()/b.total_population_estimate.sum())
print('summary frac',b.park_pct.describe(percentiles=[.1,.25,.5,.75]))
print('\nlowest fraction')
print(b.sort_values('park_pct')[['nta2020','ntaname','total_population_estimate','park_acres','park_pct','m2_per_person','age65_share_pct']].head(20).to_string(index=False,float_format=lambda x:f'{x:,.2f}'))
print('\nlowest per capita')
print(b.sort_values('m2_per_person')[['nta2020','ntaname','total_population_estimate','park_acres','park_pct','m2_per_person','age65_share_pct']].head(20).to_string(index=False,float_format=lambda x:f'{x:,.2f}'))
print('\nhighest population low fraction threshold')
print(b[b.park_pct<5].sort_values('total_population_estimate',ascending=False)[['nta2020','ntaname','total_population_estimate','park_acres','park_pct','m2_per_person']].to_string(index=False,float_format=lambda x:f'{x:,.2f}'))