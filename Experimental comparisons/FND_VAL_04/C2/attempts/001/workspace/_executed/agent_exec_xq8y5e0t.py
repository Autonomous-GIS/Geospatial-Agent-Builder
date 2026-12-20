from pathlib import Path
import os,pandas as pd,numpy as np,json
ws=Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(ws/'tract_road_accounts.csv'); r=pd.read_csv(ws/'length_reconciliation.csv')
print('account cols',a.columns.tolist(),'duplicate GEOID',a.GEOID.duplicated().sum(),'neg length',int((a.road_length_km<0).sum()),'nonfinite',int((~np.isfinite(a.road_length_km)).sum()),'min/max',a.road_length_km.min(),a.road_length_km.max(),'negative boundary removed',int((a.boundary_overlap_removed_km < -1e-8).sum()),'min removed',a.boundary_overlap_removed_km.min())
print(r[['estimate','length_km','delta_from_county_spatial_km','delta_pct']].to_string(index=False))
print('output files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in {'tract_road_accounts.csv','length_reconciliation.csv','validation.md','skill_task_state.json','analysis_summary.json'}])