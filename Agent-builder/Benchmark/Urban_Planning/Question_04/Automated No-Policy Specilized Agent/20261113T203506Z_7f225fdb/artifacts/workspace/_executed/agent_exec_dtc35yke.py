import os, json, pandas as pd, geopandas as gpd, fiona, numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
print('state:',json.loads((W/'skill_task_state.json').read_text()))
sc=pd.read_csv(D/'bronx_housing_allocation_scenarios.csv'); print('\nscenarios'); print(sc.to_string(index=False))
for file in ['bronx_housing_population_allocation_corrected.gpkg','bronx_housing_population_allocation_corrected.csv']:
 p=W/file; print('\nartifact exists',p.exists(),'bytes',p.stat().st_size if p.exists() else None)
 if p.suffix=='.gpkg':
  print('layers',fiona.listlayers(p)); g=gpd.read_file(p); print('schema',g.dtypes.astype(str).to_dict()); print('rows',len(g),'crs',g.crs,'valid',g.geometry.is_valid.all(),'ids unique',g.nta2020.is_unique,'only BX',g.nta2020.str.startswith('BX').all()); print('sums',{c:float(g[c].sum()) for c in ['estimated_residents','source_population_allocation_units','hypothetical_new_units','corrected_integer_units']}); print(g[['nta2020','estimated_residents','hypothetical_new_units','corrected_integer_units']].sort_values('corrected_integer_units',ascending=False).head(5).to_string(index=False))
 else:
  c=pd.read_csv(p); print('rows/cols',c.shape,c.columns.tolist(),'sum raw',c.hypothetical_new_units.sum(),'sum int',c.corrected_integer_units.sum())
