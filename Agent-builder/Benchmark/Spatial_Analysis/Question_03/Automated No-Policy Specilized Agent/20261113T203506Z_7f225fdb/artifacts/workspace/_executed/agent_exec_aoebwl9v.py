import os,json
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 p=os.path.join(D,f'nta_population_{b}.gpkg.metadata.json'); m=json.load(open(p))
 print(b, m)