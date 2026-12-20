import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']
paths={k:os.path.join(D,v) for k,v in {'scenario':'bronx_housing_population_allocated.gpkg','draft':'bronx_housing_allocation_draft.gpkg'}.items()}
a=gpd.read_file(paths['scenario']); b=gpd.read_file(paths['draft'])
for label,g in [('scenario',a),('draft',b)]:
 print('\n',label)
 print('rows',len(g),'unique nta',g.nta2020.nunique(),'duplicate IDs',g.nta2020[g.nta2020.duplicated()].tolist())
 print('resident sum',g.estimated_residents.sum(),'units sum',g.hypothetical_new_units.sum(),'min/max',g.hypothetical_new_units.min(),g.hypothetical_new_units.max())
 print('allocation rules',g.allocation_rule.value_counts(dropna=False).to_dict())
 print('sum units nonzero pop',g.loc[g.estimated_residents>0,'hypothetical_new_units'].sum(),'zero-pop units',g.loc[g.estimated_residents==0,'hypothetical_new_units'].sum())
print('\nNeighborhood crosscheck')
x=a[['nta2020','estimated_residents','hypothetical_new_units']].merge(b[['nta2020','estimated_residents','hypothetical_new_units']],on='nta2020',suffixes=('_provided','_draft'),validate='one_to_one')
x['difference']=x.hypothetical_new_units_draft-x.hypothetical_new_units_provided
print('same residents',np.allclose(x.estimated_residents_provided,x.estimated_residents_draft))
print('unit ratio',x.hypothetical_new_units_draft.sum()/x.hypothetical_new_units_provided.sum())
print('delta sum',x.difference.sum(),'delta range',x.difference.min(),x.difference.max())
print(x.nlargest(8,'difference').to_string(index=False))
print('\nsmallest/zero residents')
print(x.sort_values('estimated_residents_provided').head(10).to_string(index=False))
print('\nTotals if scenario exact method 12000* residents / residents total')
x['expected_12k']=12000*x.estimated_residents_provided/x.estimated_residents_provided.sum()
print('expected sum',x.expected_12k.sum(),'provided differences max', (x.expected_12k-x.hypothetical_new_units_provided).abs().max(),'draft expected diff max',(x.expected_12k-x.hypothetical_new_units_draft).abs().max())
print('totals test rounded sum',x.expected_12k.round().sum())