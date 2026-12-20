import os, pandas as pd, geopandas as gpd, json, ast
from pathlib import Path
from shapely.geometry import shape
w=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(inp/'hospitals.csv')
sel=raw[(raw.state.astype(str).str.strip().str.upper()=='WA')&(raw.county.astype(str).str.strip().str.casefold()=='king')&(raw.status.astype(str).str.strip().str.upper()=='OPEN')].copy()
out=gpd.read_file(w/'facilities.gpkg',layer='open_hospitals')
print('source-open',len(sel),'output',len(out),'ids same ordered',sel.hospital_id.astype(str).tolist()==out.hospital_id.astype(str).tolist())
print('fields retained',set(raw.columns).issubset(out.columns),'bed-null source/output',sel.beds.isna().sum(),out.beds.isna().sum())
a=pd.read_csv(w/'audit.csv')
print('audit summaries source counts',a[(a.row_type=='summary')&(a.metric=='source_records')][['scenario','value']].to_dict('records'))
print('distance pairs',a[a.row_type=='near_pair'][['scenario','source_record_ids','distance_m']].to_dict('records'))
print('unknown ids',a[a.row_type=='unknown_capacity_record'].source_record_ids.tolist())
print('known beds sum source',sel.beds.sum(),'output',out.beds.sum(),'word count',len((w/'decision_note.md').read_text().split()))
try: ast.parse((w/'analysis.py').read_text()); print('script syntax: OK')
except Exception as e: print('syntax error',e)
print('files exist', {f:(w/f).exists() and (w/f).stat().st_size for f in ['facilities.gpkg','audit.csv','decision_note.md','analysis.py']})
