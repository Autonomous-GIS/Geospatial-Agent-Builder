import os, geopandas as gpd,pandas as pd,numpy as np,json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg')).drop(columns='geometry')
e=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg')).drop(columns='geometry')
n=gpd.read_file(os.path.join(D,'nta_bronx.gpkg'))[['nta2020','ntaname']]
d=p.merge(e[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_pop','_equal')).merge(n,on='nta2020')
d['delta_equal_minus_pop']=d.hypothetical_new_units_equal-d.hypothetical_new_units_pop
mean=d.estimated_residents.mean()
print('zero residents', (d.estimated_residents==0).sum())
print(d[d.estimated_residents==0][['nta2020','ntaname']].to_string(index=False))
print('groups below mean residents',sum(d.estimated_residents<mean),'population',d.loc[d.estimated_residents<mean,'estimated_residents'].sum(),'equal units',d.loc[d.estimated_residents<mean,'hypothetical_new_units_equal'].sum(),'prop units',d.loc[d.estimated_residents<mean,'hypothetical_new_units_pop'].sum())
print('group >= mean',sum(d.estimated_residents>=mean),'pop',d.loc[d.estimated_residents>=mean,'estimated_residents'].sum(),'equal',d.loc[d.estimated_residents>=mean,'hypothetical_new_units_equal'].sum(),'prop',d.loc[d.estimated_residents>=mean,'hypothetical_new_units_pop'].sum())
print('zero NTA equal total',d.loc[d.estimated_residents==0,'hypothetical_new_units_equal'].sum())
print('positive delta sums / TV',d.delta_equal_minus_pop.clip(lower=0).sum(),abs(d.delta_equal_minus_pop).sum()/2)
print('top five share prop/equal',d.nlargest(5,'hypothetical_new_units_pop').hypothetical_new_units_pop.sum()/12000,d.nlargest(5,'hypothetical_new_units_equal').hypothetical_new_units_equal.sum()/12000)
# save joined analysis
out=os.path.join(W,'bronx_allocation_comparison.csv')
d[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','older_adult_share_pct','school_record_count']].sort_values('estimated_residents',ascending=False).to_csv(out,index=False)
print('saved',out)
