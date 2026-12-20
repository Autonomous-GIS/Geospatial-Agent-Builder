import os, subprocess, pathlib, shutil, geopandas as gpd, pandas as pd, numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); temp=ws/'_rebuild_check'
if temp.exists(): shutil.rmtree(temp)
p=subprocess.run(['python',str(ws/'prepare_maricopa_roads.py'),'--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',str(temp)],capture_output=True,text=True,timeout=300)
print('exit',p.returncode,'stdout',p.stdout.strip(),'stderr',p.stderr[-800:])
if p.returncode==0:
 a=gpd.read_file(ws/'maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio')
 b=gpd.read_file(temp/'maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio')
 ca=pd.read_csv(ws/'tract_road_inventory.csv',dtype={'GEOID':str}); cb=pd.read_csv(temp/'tract_road_inventory.csv',dtype={'GEOID':str})
 print('same lines',len(a)==len(b),'same summed km',np.isclose(a.length_m.sum(),b.length_m.sum()),'same CSV',ca.equals(cb),'row counts',len(a),len(b))
shutil.rmtree(temp)
