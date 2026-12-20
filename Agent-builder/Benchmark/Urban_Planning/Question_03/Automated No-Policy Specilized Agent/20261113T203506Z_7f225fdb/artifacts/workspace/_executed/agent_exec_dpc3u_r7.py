import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=gpd.read_file(D+'/bronx_housing_population_allocated.gpkg'); e=gpd.read_file(D+'/bronx_housing_equal_nta_allocated.gpkg'); n=gpd.read_file(D+'/nta_bronx.gpkg'); s=gpd.read_file(D+'/schools_bronx.gpkg')
meta=n[['nta2020','ntaname','ntatype','geometry']]
d=p.drop(columns='geometry').merge(e.drop(columns='geometry')[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_pop','_equal')).merge(n[['nta2020','ntaname','ntatype']],on='nta2020')
d['delta']=d.hypothetical_new_units_equal-d.hypothetical_new_units_pop
d['per1000pop']=1000*d.hypothetical_new_units_pop/d.estimated_residents.replace(0,np.nan)
d['eqper1000pop']=1000*d.hypothetical_new_units_equal/d.estimated_residents.replace(0,np.nan)
print('zero pop rows')
print(d.loc[d.estimated_residents==0,['nta2020','ntaname','ntatype','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal']].to_string(index=False))
print('\nnonzero NTA types',d.ntatype.value_counts().to_dict())
print('scenario delta > 0',sum(d.delta>1e-7),'less',sum(d.delta < -1e-7),'same',sum(np.isclose(d.delta,0)))
print('Median pop',d.estimated_residents.median(),'Equal units per 1000 among >0 median',d.loc[d.estimated_residents>0,'eqper1000pop'].median(),'range',d.loc[d.estimated_residents>0,'eqper1000pop'].min(),d.loc[d.estimated_residents>0,'eqper1000pop'].max())
print('Population shares top')
print(d.sort_values('estimated_residents',ascending=False)[['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal','delta']].head(8).round(1).to_string(index=False))
print('\nEqual winners (min five residents)')
print(d.sort_values('delta',ascending=False).loc[lambda z:z.estimated_residents>0,['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','hypothetical_new_units_pop','hypothetical_new_units_equal','delta']].head(8).round(1).to_string(index=False))
# Compare school spatial counts using sjoin
try:
 joined=gpd.sjoin(s,meta[['nta2020','geometry']],how='left',predicate='within')
 cnt=joined.groupby('nta2020').size()
 declared=p.set_index('nta2020').school_record_count
 # duplicates point on boundaries detect
 dup=joined.index.duplicated(keep=False).sum()
 print('\nspatial join records',len(joined),'matched',joined.nta2020.notna().sum(),'multimatches',dup,'count equal',int((cnt.reindex(declared.index,fill_value=0)==declared).sum()),'of',len(declared))
 print('count diffs',[(k,int(cnt.get(k,0)),int(v)) for k,v in declared.items() if cnt.get(k,0)!=v][:8])
except Exception as ex: print('sjoin issue',repr(ex))
