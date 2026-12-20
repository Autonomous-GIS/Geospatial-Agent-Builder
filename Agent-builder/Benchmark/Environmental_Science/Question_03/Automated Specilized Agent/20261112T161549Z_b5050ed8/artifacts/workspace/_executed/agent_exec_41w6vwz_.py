import os,json,pandas as pd, numpy as np
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(W/'pm25_2024_monitor_surface_validation.csv')
print('csv rows',len(d),'unique',d.site_id.nunique(),'valid raster',d.surface_valid.sum(),'withheld valid',d.query("role=='withheld'").surface_valid.sum())
print('nodata records',d.loc[~d.surface_valid,['site_id','state_fips','role','latitude','longitude']].to_string(index=False))
print('max absolute holdout error',d.query("role=='withheld'").assign(a=lambda q:q.model_error.abs()).sort_values('a',ascending=False).head(3)[['site_id','pm25_ug_m3','surface_idw8','model_error']].to_string(index=False))
p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence']['monitor_raster_sample_coverage']={'all_sites_with_valid_cells':int(d.surface_valid.sum()),'withheld_sites_with_valid_cells':int(d.query("role=='withheld'").surface_valid.sum()),'training_sites_with_valid_cells':int(d.query("role=='training'").surface_valid.sum()),'training_sites_at_nodata':d.loc[~d.surface_valid,'site_id'].tolist()}
s['unresolved_assumptions'][1]='Six training-monitor point samples fell on raster nodata; all 18 withheld points were inside valid raster cells. The stated convex-hull support is nominal and the usable sampled raster coverage excludes these six raster cells/locations.'
s['completed_operations'].append('Read back validation CSV; verified 87 unique rows, 18 valid withheld predictions, and identified six training locations sampling raster nodata.')
s['validation_gates']['coverage']='updated: all 18 withheld predictions valid; 6 of 69 training sites land on nodata and excluded from point-surface comparison.'
s['next_action']='Report concise findings; distinguish point observations and grid predictions, state that regional/station means are unweighted, and frame holdout diagnostics as internal screening validation.'
p.write_text(json.dumps(s,indent=2))