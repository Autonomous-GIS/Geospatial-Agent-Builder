import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'acs_pa.csv',dtype={'state':str,'county':str,'GEOID':str})
s=d[(d.state=='42')&(d.county=='027')].copy()
cols=['total_population_est','poverty_universe_est','below_poverty_est']
print('n',len(s),'sums',s[cols].sum().to_dict())
print('poverty universe <100',s.loc[s.poverty_universe_est<100,['GEOID','NAME']+cols].to_dict('records'))
print('zero universe',s.loc[s.poverty_universe_est==0,['GEOID','NAME']+cols].to_dict('records'))
print('max diff total-universe', (s.total_population_est-s.poverty_universe_est).max(),'diff>100',s.loc[s.total_population_est-s.poverty_universe_est>100,['GEOID','NAME']+cols].to_dict('records'))
print('aggregate pct pop',100*s.below_poverty_est.sum()/s.total_population_est.sum())
print('aggregate pct poverty universe',100*s.below_poverty_est.sum()/s.poverty_universe_est.sum())
print('mean tract pct pop',100*(s.below_poverty_est/s.total_population_est).mean())
print('mean valid poverty pct',100*(s.loc[s.poverty_universe_est>0,'below_poverty_est']/s.loc[s.poverty_universe_est>0,'poverty_universe_est']).mean())
g=gpd.read_file(r/'tracts_pa.gpkg',layer='tracts'); geos=g[g.GEOID.astype(str).str.startswith('42027')]
print('geometry n',len(geos),'unique',geos.GEOID.nunique(),'difference csv geom',len(set(s.GEOID)-set(geos.GEOID)),len(set(geos.GEOID)-set(s.GEOID)))
print('all num subset',bool((s.below_poverty_est<=s.poverty_universe_est).all()),'valid denom',bool((s.poverty_universe_est>=0).all()),'valid total',bool((s.total_population_est>0).all()))
