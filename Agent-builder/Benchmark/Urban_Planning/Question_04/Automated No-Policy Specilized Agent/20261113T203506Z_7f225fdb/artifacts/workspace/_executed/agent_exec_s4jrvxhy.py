import os,geopandas as gpd,pandas as pd,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);W=Path(os.environ['AGENT_WORKSPACE'])
src=gpd.read_file(D/'bronx_housing_population_allocated.gpkg');draft=gpd.read_file(D/'bronx_housing_allocation_draft.gpkg');out=gpd.read_file(W/'bronx_housing_population_allocation_corrected.gpkg')
j=src[['nta2020','estimated_residents','hypothetical_new_units']].merge(draft[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_ref','_draft'),validate='one_to_one')
pos=j.hypothetical_new_units_ref>0
ratio=j.loc[pos,'hypothetical_new_units_draft']/j.loc[pos,'hypothetical_new_units_ref']
print('totals',{'scenario':12000,'reference':float(j.hypothetical_new_units_ref.sum()),'draft':float(j.hypothetical_new_units_draft.sum()),'excess':float(j.hypothetical_new_units_draft.sum()-12000),'ratio_min':float(ratio.min()),'ratio_max':float(ratio.max()),'source_N':len(src),'source_unique':bool(src.nta2020.is_unique),'draft_IDs_match':set(src.nta2020)==set(draft.nta2020),'geometry_match':all(src.set_index('nta2020').loc[x].geometry.equals(draft.set_index('nta2020').loc[x].geometry) for x in src.nta2020)})
print('geography',src.nta2020.str[:2].value_counts().to_dict(),'QN row',src.loc[src.nta2020.eq('QN0151'),['nta2020','estimated_residents','hypothetical_new_units']].to_dict('records'))
print('outputs',{'N':len(out),'BX_scope':set(out.nta2020)==set(src.loc[src.nta2020.str.startswith('BX'),'nta2020']),'geom_valid':bool(out.geometry.is_valid.all()),'crs':str(out.crs),'raw_sum':float(out.hypothetical_new_units.sum()),'int_sum':int(out.corrected_integer_units.sum()),'pop_denominator':float(out.estimated_residents.sum()),'raw_formula_max_abs_err':float(np.max(np.abs(out.hypothetical_new_units-12000*out.estimated_residents/out.estimated_residents.sum()))),'integer_sum_check':int(out.corrected_integer_units.sum())==12000})
print('csv',pd.read_csv(W/'bronx_housing_population_allocation_corrected.csv').shape)
print('QN representative coords',src.loc[src.nta2020.eq('QN0151'),'geometry'].iloc[0].representative_point().coords[:])