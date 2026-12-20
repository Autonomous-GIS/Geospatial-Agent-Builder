import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=gpd.read_file(D+'/bronx_housing_population_allocated.gpkg'); e=gpd.read_file(D+'/bronx_housing_equal_nta_allocated.gpkg')
print('rows',len(p),len(e),'unique IDs',p.nta2020.nunique(),e.nta2020.nunique(),'same ids',set(p.nta2020)==set(e.nta2020))
print('totals pop',p.estimated_residents.sum(),'older weighted count', (p.estimated_residents*p.older_adult_share_pct/100).sum(),'school records',p.school_record_count.sum(),'units pop',p.hypothetical_new_units.sum(),'equal units',e.hypothetical_new_units.sum())
print('older share range',p.older_adult_share_pct.min(),p.older_adult_share_pct.max())
d=p.drop(columns='geometry').merge(e.drop(columns='geometry')[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_pop','_equal'))
d['delta_equal_minus_pop']=d.hypothetical_new_units_equal-d.hypothetical_new_units_pop
d['pop_units_per_1k']=1000*d.hypothetical_new_units_pop/d.estimated_residents
d['equal_units_per_1k']=1000*d.hypothetical_new_units_equal/d.estimated_residents
d['pop_units_per_schoolrec']=d.hypothetical_new_units_pop/d.school_record_count.replace(0,np.nan)
d['equal_units_per_schoolrec']=d.hypothetical_new_units_equal/d.school_record_count.replace(0,np.nan)
print('\nLargest equal gain')
print(d.sort_values('delta_equal_minus_pop',ascending=False)[['nta2020','estimated_residents','older_adult_share_pct','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','pop_units_per_1k','equal_units_per_1k']].head(10).round(2).to_string(index=False))
print('\nLargest equal loss')
print(d.sort_values('delta_equal_minus_pop')[['nta2020','estimated_residents','older_adult_share_pct','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','pop_units_per_1k','equal_units_per_1k']].head(10).round(2).to_string(index=False))
print('\nsummary')
print(d[['hypothetical_new_units_pop','hypothetical_new_units_equal','delta_equal_minus_pop','pop_units_per_1k','equal_units_per_1k']].describe().round(2).to_string())
print('zero schools',d.school_record_count.eq(0).sum(),'min school',d.school_record_count.min(),'max',d.school_record_count.max())
