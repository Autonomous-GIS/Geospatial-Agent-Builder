import os, geopandas as gpd, pandas as pd, fiona, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
print('word count',len((ws/'decision_note.md').read_text().split()))
print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['roads_reviewed.gpkg','audit.csv','decision_note.md','analysis.py','analysis_summary.json']])
with fiona.open(ws/'roads_reviewed.gpkg',layer='roads_reviewed') as s: print('gpkg',len(s),s.crs,s.schema)
a=pd.read_csv(ws/'audit.csv')
print('audit',len(a),'unique ID',a.LINEARID.nunique(),'null ID',a.LINEARID.isna().sum(),'metric sum',round(a.length_m.sum(),3),round(a.inside_kc_m.sum(),3),round(a.outside_kc_m.sum(),3))
print('flags',a[['geom_valid','geom_empty','zero_length','repeat_geom','kc_boundary_contact','kc_outside_gt_1cm']].sum().to_dict())
print('state fields',json.loads((ws/'analysis_summary.json').read_text())['feature_count'])
