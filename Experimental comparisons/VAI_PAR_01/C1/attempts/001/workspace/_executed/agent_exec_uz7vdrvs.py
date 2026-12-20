import pandas as pd, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'),dtype={'GEOID':str})
c=x[x.GEOID.str.startswith('42027')].copy()
print('rows',len(c),'totals',c[['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())
print('zero denom', c[c.poverty_universe_est==0][['GEOID','NAME','total_population_est','below_poverty_est']].to_string(index=False))
print('negative/inconsistent counts', ((c.below_poverty_est>c.poverty_universe_est)&(c.poverty_universe_est>0)).sum())
print('population versus poverty diff', (c.total_population_est-c.poverty_universe_est).describe().to_dict())
print('rates', c.below_poverty_est.sum()/c.total_population_est.sum()*100, c.below_poverty_est.sum()/c.poverty_universe_est.sum()*100)
print('tracts',c.GEOID.nunique())