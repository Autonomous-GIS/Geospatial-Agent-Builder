import os, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\nFILE',f)
 if f.endswith('.json'): print(open(p).read()[:4000]); continue
 try:
  x=gpd.read_file(p); print('rows',len(x),'crs',x.crs,'cols',list(x.columns)); print(x.drop(columns='geometry').head(4).to_string(index=False))
 except Exception as e: print(e)