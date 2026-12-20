import json,pathlib,os,geopandas as gpd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); n=gpd.read_file(W/'neighborhoods.geojson'); p=json.loads((W/'park_nta_membership.json').read_text());s=json.loads((W/'school_nta_membership.json').read_text())
for name in ['Greenpoint','Williamsburg','Brooklyn Heights-Cobble Hill','Park Slope-Gowanus','Coney Island']:
 x=n[n.ntaname==name]
 if len(x):
  code=x.iloc[0].nta2020;print(name,code,len(p.get(code,[])),len(s.get(code,[])))
print('zero park',[(r.ntaname,r.nta2020) for _,r in n.iterrows() if not p.get(r.nta2020)])
print('zero school',[(r.ntaname,r.nta2020) for _,r in n.iterrows() if not s.get(r.nta2020)])
