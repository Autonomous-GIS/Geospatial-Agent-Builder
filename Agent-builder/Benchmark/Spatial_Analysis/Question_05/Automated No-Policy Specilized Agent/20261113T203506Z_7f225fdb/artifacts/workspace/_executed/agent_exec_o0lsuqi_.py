import json,os
for b in ['brooklyn','queens']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f'nta_population_{b}.gpkg.metadata.json')
 d=json.load(open(p)); print(b,json.dumps(d,indent=2))