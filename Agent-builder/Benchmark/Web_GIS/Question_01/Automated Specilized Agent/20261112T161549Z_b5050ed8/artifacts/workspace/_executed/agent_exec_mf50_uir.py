from pathlib import Path
import geopandas as gpd, os, json
D=Path(os.environ['AGENT_DATA_DIR'])
for f in D.glob('*'):
 try:
  g=gpd.read_file(f)
  print('\n',f.name,'rows',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds.tolist())
  print('columns',list(g.columns))
  print(g.head(2).to_string(index=False)[:2500])
 except Exception as e: print(f,e)