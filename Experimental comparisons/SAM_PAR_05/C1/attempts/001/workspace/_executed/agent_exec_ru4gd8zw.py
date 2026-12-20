import pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':'string'});a['GEOID']=a.GEOID.str.zfill(11)
k=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_measures.csv'),dtype={'GEOID':'string'})
geo=k.GEOID
king=a[a.GEOID.str.startswith('53033')]
print(king[['GEOID','poverty_universe_est','below_poverty_est']].isna().sum())
print(king[(king.poverty_universe_est.isna())|(king.poverty_universe_est<=0)|(king.below_poverty_est.isna())|(king.below_poverty_est<0)|(king.below_poverty_est>king.poverty_universe_est)][['GEOID','poverty_universe_est','below_poverty_est']].to_string(index=False))