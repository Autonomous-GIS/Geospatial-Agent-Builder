import geopandas as gpd, pandas as pd, numpy as np, os, json, ast
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
x=pd.read_csv(ws/'results.csv',dtype={'county_geoid':'string'})
print('counts by class',x.comparison.value_counts().to_dict(),'n',len(x),'unique source/id',x.source_row.nunique(),x.LINEARID.nunique())
print('flags consistent',bool((x.recorded_county_match==x.county_geoid.eq('42027')).all()),bool((x.mapped_intersects_county==x.comparison.isin(['both','mapped_intersection_only'])).all()))
print('lengths sum csv km',x.county_clipped_length_m.sum()/1000,'positive mapped',int((x.mapped_intersects_county & (x.county_clipped_length_m>0)).sum()),'code-only positive',int((x.loc[x.comparison.eq('recorded_code_only'),'county_clipped_length_m']>0).sum()))
print('note words',len((ws/'decision_note.md').read_text().split()),'script syntax',bool(ast.parse((ws/'analysis.py').read_text())))
print('files',[(n,(ws/n).stat().st_size) for n in ['results.csv','decision_note.md','analysis.py']])
print('state complete',json.loads((ws/'skill_task_state.json').read_text())['completed'])
