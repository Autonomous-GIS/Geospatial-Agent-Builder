import pandas as pd, pathlib, numpy as np, json
w=pathlib.Path('/tmp/gis_run_gjo1aokp/workspace')
x=pd.read_csv(w/'road_development_sensitivity.csv')
print(x.to_string(index=False))
# Reconcile county vs grids by totals and derived proportions
for c in x.county.unique():
 z=x[x.county==c].set_index('scale')
 q=z.loc['county'];
 for sc in ['5-km grid','20-km grid']:
  g=z.loc[sc]
  print(c,sc,'road km delta',g.mapped_road_length_km-q.mapped_road_length_km,'developed road share delta',g.road_length_in_developed_share-q.road_length_in_developed_share,'area share delta',g.developed_land_area_share-q.developed_land_area_share)
print('methods created', (w/'methods.md').exists(), 'state status',json.loads((w/'skill_task_state.json').read_text())['status'])