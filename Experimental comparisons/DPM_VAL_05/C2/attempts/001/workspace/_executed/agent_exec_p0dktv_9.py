from pathlib import Path
import os, geopandas as gpd, pandas as pd
ws=Path(os.environ['AGENT_WORKSPACE'])
note=(ws/'decision_note.md').read_text()
print('wordcount',len(note.split()),'files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in ['validated_tracts.gpkg','coverage_audit.csv','decision_note.md','analysis.py']])
a=pd.read_csv(ws/'coverage_audit.csv',dtype={'GEOID':str})
g=gpd.read_file(ws/'validated_tracts.gpkg',layer='validated_tracts')
print('audit',a.shape,a.merge_status.value_counts().to_dict(),'usable',int(a.usable_comparison.sum()), 'reason',a.exclusion_reason.value_counts().head().to_dict())
print('GPKG',g.shape,g.crs,'unique ids',g.GEOID.nunique(),'usable',int(g.usable_comparison.sum()),'invalid',int((~g.geometry.is_valid).sum()))
print('missing income',int(g.median_household_income_usd_est.isna().sum()), 'zero universe',int((g.poverty_universe_est==0).sum()), 'zero income',int((g.median_household_income_usd_est==0).sum()))
print(note)
