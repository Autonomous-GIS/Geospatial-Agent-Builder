import os, pathlib, hashlib, pandas as pd, geopandas as gpd, numpy as np, json
from PIL import Image
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); inp=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['dfw_hospitals_map.png','map_comparison.png','map_audit.md']:
 p=ws/fn; print(fn, p.exists(), p.stat().st_size if p.exists() else None, hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else None)
for fn in ['dfw_hospitals_map.png','map_comparison.png']:
 im=Image.open(ws/fn); im.verify(); im=Image.open(ws/fn); print(fn, im.format, im.size, im.mode)
d=pd.read_csv(inp/'hospitals.csv'); co=gpd.read_file(inp/'counties.geojson')
ms=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
s=d[(d.state=='TX')&d.county.isin(ms)].copy()
print('input checks',len(d),len(s),s.hospital_id.nunique(),s.duplicated(['latitude','longitude']).sum(), s[['latitude','longitude']].isna().sum().to_dict(), s.status.value_counts().to_dict(),s.source.value_counts().to_dict())
print('audit text status', (ws/'map_audit.md').read_text().count('## '), 'state artifacts',json.loads((ws/'skill_task_state.json').read_text())['artifacts'])
