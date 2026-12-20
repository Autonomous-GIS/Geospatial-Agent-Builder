import os, json, pandas as pd
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
import geopandas as gpd
for f in os.listdir(base):
 p=os.path.join(base,f)
 if f.endswith('.gpkg'):
  try:
   import pyogrio
   print('\nFILE',f,'layers',pyogrio.list_layers(p))
   for layer in pyogrio.list_layers(p)[:,0]:
    x=gpd.read_file(p,layer=layer)
    print(layer, x.shape, x.crs, list(x.columns), '\n',x.head(2).drop(columns='geometry').to_dict('records'))
  except Exception as e: print(type(e),e)
 else:
  df=pd.read_csv(p); print('\nCSV',f,df.shape,list(df.columns)); print(df.head(10).to_string(index=False))
state={'objective':'Compare two supplied hypothetical Bronx housing allocations at neighborhood/NYC NTA level, contextualized by provided demographic estimates and school-site records; distinguish allocations from actual developable capacity.','definitions':{'allocation':'scenario-assigned housing units, not observed development or capacity','neighborhood_support':'NTA polygons if input alignment confirms'},'selected_method':'Inspect supplied scenario CSV and allocated GeoPackages; aggregate/compare units and calculate demographic-context metrics at NTA level; spatially relate school-site records only as inventory context, not capacity/adequacy.','required_inputs':[],'verified_evidence':[],'completed_operations':[],'unresolved_assumptions':['Need inspect schemas, scenario meanings, demographic vintage/denominators and school record meanings.','No zoning, parcel feasibility, ownership, infrastructure, constraints, or building-level capacity data supplied.'],'validation_gates':['Reconcile allocation totals and neighborhood joins','Check demographic units/denominators and missingness','Check school point eligibility/duplicates and spatial assignment','Do not infer developable capacity from allocation or school proximity'],'next_action':'Inspect supplied data schemas and metadata.'}
open(os.path.join(ws,'skill_task_state.json'),'w').write(json.dumps(state,indent=2))