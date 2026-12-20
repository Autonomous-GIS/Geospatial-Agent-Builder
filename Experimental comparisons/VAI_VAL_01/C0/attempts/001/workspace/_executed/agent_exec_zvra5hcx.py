import pandas as pd, os
acs=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(acs.shape,acs.county.nunique(),acs.GEOID.nunique(),acs.isna().sum().to_dict())
print('county lengths',acs.county.str.len().value_counts().to_dict(),'state',acs.state.value_counts().to_dict())
print('poverty denom zeros', (acs.poverty_universe_est==0).sum(), 'below > universe', (acs.below_poverty_est>acs.poverty_universe_est).sum(), 'negative', ((acs.below_poverty_est<0)|(acs.poverty_universe_est<0)).sum())
print(acs.groupby('county').agg(tracts=('GEOID','nunique'),pop=('total_population_est','sum'),univ=('poverty_universe_est','sum'),below=('below_poverty_est','sum')).head())
