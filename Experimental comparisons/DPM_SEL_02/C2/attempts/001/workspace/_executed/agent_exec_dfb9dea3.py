import os,json,hashlib
from pathlib import Path
import pandas as pd, geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
files=['king_tract_demographics.gpkg','join_report.csv','methods.md','skill_task_state.json']
for f in files: print(f,(w/f).exists(),(w/f).stat().st_size if (w/f).exists() else None)
g=gpd.read_file(w/'king_tract_demographics.gpkg',layer='king_tract_demographics')
r=pd.read_csv(w/'join_report.csv',dtype=str)
m=(w/'methods.md').read_text(); state=json.loads((w/'skill_task_state.json').read_text())
print('join report rows',len(r),'unique checks',r.check.nunique(),'dup check',r.check.duplicated().sum())
print('keys',len(g),g.GEOID.nunique(),'null keys',g.GEOID.isna().sum(),'crs',g.crs,'geom null/empty/invalid',g.geometry.isna().sum(),g.geometry.is_empty.sum(),(~g.geometry.is_valid).sum())
print('counts nulls',g[['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est','below_poverty_pct_est']].isna().sum().to_dict())
print('zero denominator',int(g.poverty_universe_est.eq(0).sum()),'derived null',int(g.below_poverty_pct_est.isna().sum()))
print('report zero GEOID',r.loc[r.check.eq('poverty_universe_zero_geoids'),'value'].tolist())
print('methods current statement', [line.strip() for line in m.splitlines() if 'zero or missing denominator' in line])
print('input hashes verified',hashlib.sha256((root/'tracts_wa.gpkg').read_bytes()).hexdigest(),hashlib.sha256((root/'acs_wa.csv').read_bytes()).hexdigest())
print('state unresolved',state.get('unresolved_assumptions'))
