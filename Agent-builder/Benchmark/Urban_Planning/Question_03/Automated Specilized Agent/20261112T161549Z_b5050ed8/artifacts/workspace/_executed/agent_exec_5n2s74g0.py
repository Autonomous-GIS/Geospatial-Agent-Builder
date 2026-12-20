import os, pandas as pd, geopandas as gpd, numpy as np, json
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
files={n:gpd.read_file(os.path.join(base,f)) for n,f in [('nta','nta_bronx.gpkg'),('pop','bronx_housing_population_allocated.gpkg'),('equal','bronx_housing_equal_nta_allocated.gpkg'),('schools','schools_bronx.gpkg')]}
nta,pop,eq,sch=files['nta'],files['pop'],files['equal'],files['schools']
print('CRS and validity:', [(k,str(v.crs),int(v.geometry.is_valid.sum()),int(v.geometry.isna().sum()),int(v.geometry.is_empty.sum())) for k,v in files.items()])
for k,x in [('pop',pop),('eq',eq)]:
 print(k,'totals',x[['estimated_residents','hypothetical_new_units','school_record_count']].sum().to_dict(),'unique id',x.nta2020.nunique(),'null',x.isna().sum().to_dict())
 print('allocation min/max',x.hypothetical_new_units.min(),x.hypothetical_new_units.max(),'range residents',x.estimated_residents.min(),x.estimated_residents.max(),'old share',x.older_adult_share_pct.min(),x.older_adult_share_pct.max())
print('school records',len(sch),'ATS unique',sch.ATS.nunique(),'Building_C unique',sch.Building_C.nunique(),'Location_C unique',sch.Location_C.nunique(),'null',sch.isna().sum().to_dict())
print('geometry bounds',sch.total_bounds,nta.total_bounds)
# point polygon join contains/intersects direct
j=gpd.sjoin(sch[['ATS','Name','geometry']],nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('within counts assigned',j.nta2020.notna().sum(),'unassigned',j.nta2020.isna().sum(),'multiple rows',j.ATS.duplicated().sum())
counts=j.dropna(subset=['nta2020']).groupby('nta2020').size()
print('counts match supplied', (counts.reindex(pop.nta2020,fill_value=0).to_numpy()==pop.school_record_count.to_numpy()).sum(),'of',len(pop),'sum',counts.sum())
print('discrepancies',pd.DataFrame({'nta2020':pop.nta2020,'given':pop.school_record_count,'point_within':pop.nta2020.map(counts).fillna(0).astype(int)}).query('given != point_within').to_dict('records'))
print('missing IDs overlap', set(pop.nta2020)^set(eq.nta2020),set(pop.nta2020)^set(nta.nta2020))
print('pop/equal demographics consistent',pop[['nta2020','estimated_residents','older_adult_share_pct','school_record_count']].merge(eq,on='nta2020',suffixes=('_p','_e')).eval('estimated_residents_p == estimated_residents_e').all(), (pop.older_adult_share_pct.to_numpy()==eq.older_adult_share_pct.to_numpy()).all())
