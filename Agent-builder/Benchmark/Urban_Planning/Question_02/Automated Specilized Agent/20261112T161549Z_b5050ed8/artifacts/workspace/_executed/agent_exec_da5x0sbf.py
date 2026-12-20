import os, json, pandas as pd
from pathlib import Path
import geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print(pd.read_csv(D/'bronx_housing_allocation_scenarios.csv').to_string(index=False))
for fn in ['nta_bronx.gpkg','bronx_housing_population_allocated.gpkg','bronx_housing_equal_nta_allocated.gpkg']:
 p=D/fn
 print('\n',fn)
 try:
  import fiona
  print('layers',fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   x=gpd.read_file(p,layer=lyr)
   print('shape',x.shape,'crs',x.crs,'geom',x.geometry.geom_type.value_counts().to_dict())
   print('fields',x.dtypes.astype(str).to_dict())
   print(x.drop(columns='geometry').head(3).to_string(index=False))
 except Exception as e: print(type(e).__name__,e)
state={'objective':'Compare Bronx neighborhood distribution of hypothetical housing units under supplied population-proportional and equal-per-neighborhood allocations; quantify sensitivity and geographic implications.', 'definitions':{'neighborhood':'Bronx NTA polygons in supplied files (verify identifiers and counts)','population proportional':'supplied population-allocated scenario','equal':'supplied equal-per-NTA scenario','units':'hypothetical unit allocations; determine from inputs'},'selected_method':'Read supplied scenario allocation data and geography; validate NTA coverage, allocation totals, and compare distributions via neighborhood totals, per-capita allocation if denominator supplied, and concentration/redistribution metrics.', 'required_inputs':[{'file':'bronx_housing_allocation_scenarios.csv','date':'not specified','units':'allocation scenario inputs','provenance':'user-supplied'}, {'file':'nta_bronx.gpkg','date':'not specified','units':'Bronx NTA geography','provenance':'user-supplied'}, {'file':'bronx_housing_population_allocated.gpkg','date':'not specified','units':'scenario allocation','provenance':'user-supplied'}, {'file':'bronx_housing_equal_nta_allocated.gpkg','date':'not specified','units':'scenario allocation','provenance':'user-supplied'}], 'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['Whether these are integer or fractional allocations; time period/population source not known until file inspection.','NTA is used as the neighborhood proxy because geography is provided.'], 'validation_gates':['Check unique neighborhood identifiers and one-to-one joins','Check scenario allocation sums against total; allocation units and missing values','Compare geographies and reconcile any unmatched NTA rows','Ensure claims concern scenario allocation, not actual development or forecast'], 'next_action':'Inspect supplied data schema, then compute sensitivity metrics and verify outputs.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))