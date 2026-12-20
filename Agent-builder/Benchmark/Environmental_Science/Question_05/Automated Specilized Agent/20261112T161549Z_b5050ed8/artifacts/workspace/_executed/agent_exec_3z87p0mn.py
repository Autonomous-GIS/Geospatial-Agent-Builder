import os,json
from pathlib import Path
import geopandas as gpd, rasterio, pandas as pd
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
state={'objective':'Assess 2024 PM2.5 interpolation surface reliability against deliberately withheld sites, characterize withheld observations and spatial coverage, and limit inference to unsampled locations.','definitions':{'target':'difference between supplied IDW raster predictions and measured PM2.5 at withheld sites','time':'2024 (specific dates/integration windows to verify)','entity':'monitoring site; held-out site is independent of model construction only if withholding is site-level'},'selected_method':'Extract raster values at withheld site coordinates; evaluate paired residuals and spatial coverage/distribution; compare training support and withheld sites; avoid claiming transferability without spatially structured validation.','inputs':[],'verified_evidence':[],'completed_operations':[],'unresolved_assumptions':[],'validation_gates':[],'next_action':'Inspect schemas, units, periods, CRS, raster metadata, and validation split.'}
for name in ['epa_2024_interpolation_methods.csv','epa_2024_training_sites.gpkg','epa_2024_withheld_sites.gpkg','epa_2024_idw_8_neighbors.tif']:
 p=d/name; state['inputs'].append({'path':str(p),'bytes':p.stat().st_size})
print(pd.read_csv(d/'epa_2024_interpolation_methods.csv').to_string(index=False))
for name in ['epa_2024_training_sites.gpkg','epa_2024_withheld_sites.gpkg']:
 g=gpd.read_file(d/name)
 print('\n',name,'count',len(g),'CRS',g.crs,'geometry',g.geom_type.value_counts().to_dict())
 print(g.dtypes.to_string()); print(g.head(5).to_string(index=False)); print('bounds',g.total_bounds)
with rasterio.open(d/'epa_2024_idw_8_neighbors.tif') as r:
 print('\nraster',r.profile,'bounds',r.bounds,'tags',r.tags())
state['verified_evidence']=['Source files enumerated in AGENT_DATA_DIR; metadata inspection underway.']
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))