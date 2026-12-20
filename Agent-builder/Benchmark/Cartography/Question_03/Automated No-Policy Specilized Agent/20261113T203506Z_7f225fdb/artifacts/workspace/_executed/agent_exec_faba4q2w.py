import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg.metadata.json'); d=json.load(open(p)); print(json.dumps(d,indent=2)[:8500])
