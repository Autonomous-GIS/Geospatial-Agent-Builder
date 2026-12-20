import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; nta=gpd.read_file(D+'/nta_bronx.gpkg'); pop=gpd.read_file(D+'/bronx_housing_population_allocated.gpkg'); schools=gpd.read_file(D+'/schools_bronx.gpkg')
j=gpd.sjoin(schools,nta[['nta2020','geometry']],how='left',predicate='within')
c=j.groupby('nta2020').size().rename('recount')
x=pop[['nta2020','estimated_residents','school_record_count','hypothetical_new_units']].set_index('nta2020').join(c).fillna({'recount':0})
x['diff']=x.recount-x.school_record_count
print('count mismatch NTA count',int((x['diff']!=0).sum()),'sum provided',x.school_record_count.sum(),'sum recount',x.recount.sum())
print(x[x['diff']!=0].to_string())
print('zero-pop NTAs',int((x.estimated_residents==0).sum()),x[x.estimated_residents==0][['school_record_count','recount','hypothetical_new_units']].to_string())
print('zero count NTA residents>0',int(((x.school_record_count==0)&(x.estimated_residents>0)).sum()),'residents sum',x.loc[(x.school_record_count==0)&(x.estimated_residents>0),'estimated_residents'].sum())
print('per residents quantiles only >=10000 population',x[x.estimated_residents>=10000].assign(schools_per_10k=lambda a:a.recount/a.estimated_residents*10000).schools_per_10k.quantile([0,.1,.25,.5,.75,.9,1]).round(2).to_dict())
print('site school-records 484 all points')
