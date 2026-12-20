import os,csv,json,pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=root/'hospitals.csv'
with p.open(newline='',encoding='utf-8-sig') as f:
 r=csv.DictReader(f); print('fields',r.fieldnames); rows=[next(r) for _ in range(4)]; print(rows)
g=json.load(open(root/'counties.geojson')); print(g.keys(),len(g.get('features',[]))); print(g['features'][0].keys()); print(g['features'][0]['properties']); print(g['features'][0]['geometry']['type'])