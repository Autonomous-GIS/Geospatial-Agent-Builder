import geopandas as gpd, os, pandas as pd
b=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'park_property_area_nta.gpkg'));b=b[b.boroname.eq('Brooklyn')].copy(); b['pct']=100*b.park_property_fraction;b['sqm_person']=b.park_property_m2/b.total_population_estimate;b['acres']=b.park_property_m2/4046.8564224
valid=b[b.total_population_estimate.notna()].copy();print('valid n',len(valid),'pop',valid.total_population_estimate.sum(),'overall area fraction based sums',valid.park_property_m2.sum()/pd.to_numeric(valid.shape_area).sum(),'per resident',valid.park_property_m2.sum()/valid.total_population_estimate.sum(),'median pct',valid.pct.median(),'median sqm person',valid.sqm_person.median())
cols=['nta2020','ntaname','total_population_estimate','acres','pct','sqm_person','age65_share_pct']
print('LOWEST 18 by per resident:');print(valid.sort_values('sqm_person')[cols].head(18).to_string(index=False,float_format=lambda x:f'{x:,.3f}'))
print('Highest pop among <= 1%');print(valid[valid.pct<=1].sort_values('total_population_estimate',ascending=False)[cols].to_string(index=False,float_format=lambda x:f'{x:,.3f}'))
print('Population concentration <=1%',valid[valid.pct<=1].total_population_estimate.sum(),valid[valid.pct<=1].total_population_estimate.sum()/valid.total_population_estimate.sum())
print('counts thresholds',[(x,int((valid.pct<x).sum())) for x in [1,2,3,5]])