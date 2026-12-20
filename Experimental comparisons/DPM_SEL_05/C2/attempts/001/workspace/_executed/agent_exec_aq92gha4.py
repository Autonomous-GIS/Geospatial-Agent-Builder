import os, geopandas as gpd, pandas as pd, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note=(ws/'decision_note.md').read_text()
obs=pd.read_csv(ws/'observations.csv',dtype={'site_id':str,'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
sites=gpd.read_file(ws/'sites.gpkg',layer='sites')
print('note words',len(note.split()),'files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['sites.gpkg','observations.csv','decision_note.md','analysis.py']])
print('obs rows',len(obs),'unique obs id',obs.observation_id.nunique(),'unique sites',obs.site_id.nunique(),'sites rows',len(sites),'geom missing',sites.geometry.isna().sum(),'crs',sites.crs)
print('status',sites.county_assignment_status.value_counts(dropna=False).to_dict(),'eligible',obs.county_comparison_usable.value_counts(dropna=False).to_dict())
print('site links unmatched',len(set(obs.site_id)-set(sites.site_id)),'fips disagreements',sum(sites.recorded_geoid != sites.spatial_geoid))
print('id sample',obs[['site_id','monitor_id','channel_id','date_local','sample_duration']].head(3).to_dict('records'))
print('note\n',note)
