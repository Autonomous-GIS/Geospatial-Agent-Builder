import os, geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
p=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg')).drop(columns='geometry')
e=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg')).drop(columns='geometry')
n=gpd.read_file(os.path.join(D,'nta_bronx.gpkg'))[['nta2020','ntaname','ntatype']].drop_duplicates()
d=p.merge(e[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_pop','_eq')).merge(n,on='nta2020')
d['delta']=d.hypothetical_new_units_pop-d.hypothetical_new_units_eq
d['pop_share']=d.estimated_residents/d.estimated_residents.sum()
d['equal_per_1000res']=240/d.estimated_residents.replace(0,np.nan)*1000
d['prop_per_1000res']=d.hypothetical_new_units_pop/d.estimated_residents.replace(0,np.nan)*1000
print('prop high/equal low count',sum(d.delta>1e-8),'equal high',sum(d.delta < -1e-8),'equal approx',sum(abs(d.delta)<=1e-8))
print('pearson pop vs units',d[['estimated_residents','hypothetical_new_units_pop']].corr().iloc[0,1])
print('Rank corr',d[['estimated_residents','hypothetical_new_units_pop']].corr(method='spearman').iloc[0,1])
print('top population allocation')
print(d.nlargest(8,'hypothetical_new_units_pop')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','delta']].to_string(index=False))
print('bottom population allocation')
print(d.nsmallest(8,'hypothetical_new_units_pop')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','delta']].to_string(index=False))
print('largest gain equal')
print(d.nsmallest(8,'delta')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_eq','delta']].to_string(index=False))
print('largest gain pop')
print(d.nlargest(8,'delta')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_eq','delta']].to_string(index=False))
print('sum population in below threshold NTAs',d.loc[d.estimated_residents<1404779/50,'estimated_residents'].sum(), 'count',sum(d.estimated_residents<1404779/50))
print('median per capita ratios',d[['prop_per_1000res','equal_per_1000res']].median().to_dict())
print('max/min population allocation ratio (positive)',d.loc[d.hypothetical_new_units_pop>0,'hypothetical_new_units_pop'].max()/d.loc[d.hypothetical_new_units_pop>0,'hypothetical_new_units_pop'].min())
print('alloc/pop equal scenario range',d.equal_per_1000res.min(),d.equal_per_1000res.max())