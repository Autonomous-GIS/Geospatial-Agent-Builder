import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print('ARTIFACTS')
for name in ['ida_tract_area_weighted_exposure.csv','ida_exposure_assessment_summary.json','skill_task_state.json']:
 p=W/name; print(name,p.exists(),p.stat().st_size if p.exists() else None)
 if p.suffix=='.json' and p.exists():
  x=json.loads(p.read_text()); print(json.dumps(x,indent=2)[:4500])
 if p.suffix=='.csv' and p.exists(): print(pd.read_csv(p).to_string(index=False))
