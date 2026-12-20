import os,json,csv
from pathlib import Path
import pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
f=D/'facilities_brooklyn.csv'
df=pd.read_csv(f, nrows=8)
print('CSV columns/types/sample:')
print(df.dtypes.to_string()); print(df.to_string(index=False, max_cols=20))
print('CSV rows',sum(1 for _ in open(f,encoding='utf-8'))-1)
try:
 import fiona
 gp=D/'nta_brooklyn.gpkg'
 print('layers',fiona.listlayers(gp))
 for layer in fiona.listlayers(gp):
  with fiona.open(gp,layer=layer) as src:
   print(layer, 'count',len(src),'crs',src.crs,'driver',src.driver,'schema',src.schema,'bounds',src.bounds)
   print('sample props',next(iter(src))['properties'])
except Exception as e: print(type(e),e)
# state
state={'objective':'Assess sufficiency of supplied Brooklyn facilities records and neighborhood boundaries for neighborhood service-availability analysis; identify defensible uses, geographic coverage problems, and interpretive limitations.','definitions':{'facility_record':'A row in facilities_brooklyn.csv; entity vs location/service status not yet verified.','neighborhood':'Polygon feature in nta_brooklyn.gpkg; reporting geography pending metadata inspection.'},'selected_method':'Inspect schemas, data types, key uniqueness, missingness, category/time/status fields, geometry/CRS/extent/validity; compare coverage and spatial relationships; distinguish representational coverage from completeness/availability.','required_inputs':[{'path':'data/facilities_brooklyn.csv','date_units_provenance':'not yet established'}, {'path':'data/nta_brooklyn.gpkg','date_units_provenance':'not yet established'}],'verified_evidence':[],'completed_operations':['Inventoried supplied files'],'unresolved_assumptions':['facility source, date, inclusion criteria, operational status, and service definition unknown','boundary vintage and meaning unknown'],'validation_gates':['inspect source metadata and schemas','validate CRS/geometry and borough coverage','test facility points and boundary attribution','assess field quality and temporal/status limitations'],'next_action':'Inspect datasets and perform coverage/quality checks.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
