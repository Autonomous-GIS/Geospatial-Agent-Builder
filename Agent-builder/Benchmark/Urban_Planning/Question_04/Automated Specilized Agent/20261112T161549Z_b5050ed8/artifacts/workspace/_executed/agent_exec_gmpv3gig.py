import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']
a=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg'))
b=gpd.read_file(os.path.join(D,'bronx_housing_allocation_draft.gpkg'))
m=a[['nta2020','estimated_residents','hypothetical_new_units','geometry']].merge(b[['nta2020','estimated_residents','hypothetical_new_units','geometry']],on='nta2020',suffixes=('_ref','_draft'),validate='one_to_one')
print('CRS',a.crs,b.crs,'valid geometry',a.geometry.is_valid.all(),b.geometry.is_valid.all())
print('geometry equals count',sum(x.equals(y) for x,y in zip(m.geometry_ref,m.geometry_draft)),'of',len(m))
print('residents equal',np.array_equal(m.estimated_residents_ref,m.estimated_residents_draft))
print('draft = 1.2 ref max residual',np.max(np.abs(m.hypothetical_new_units_draft-1.2*m.hypothetical_new_units_ref)))
print('reference = pop formula max residual',np.max(np.abs(m.hypothetical_new_units_ref-12000*m.estimated_residents_ref/m.estimated_residents_ref.sum())))
print('pop total',int(m.estimated_residents_ref.sum()),'zero pop NTAs',int((m.estimated_residents_ref==0).sum()), 'positive pop NTAs',int((m.estimated_residents_ref>0).sum()))
frac=12000*m.estimated_residents_ref/m.estimated_residents_ref.sum()
base=np.floor(frac).astype(int)
remaining=12000-base.sum()
remainders=frac-base
order=np.lexsort((m.nta2020.to_numpy(),-remainders.to_numpy()))
ints=base.copy(); ints[order[:remaining]]+=1
print('floor total',base.sum(),'remainders assigned',remaining,'integer sum',ints.sum(),'largest remainders NTA',m.nta2020.iloc[order[:remaining]].tolist())
print('largest fractional vs integer difference',np.max(np.abs(ints-frac)))
print('sample allocations',pd.DataFrame({'nta':m.nta2020,'pop':m.estimated_residents_ref,'exact':frac,'integer':ints}).sort_values('pop',ascending=False).head(8).to_string(index=False))