import os,pandas as pd
base=os.environ['AGENT_DATA_DIR']
for f in ['asthma_summary_a.csv','asthma_summary_b.csv']:
 d=pd.read_csv(os.path.join(base,f)); print('\n',f,d.shape,d.columns.tolist());print(d.head(6).to_string(index=False)); print(d.describe(include='all').to_string())
d=pd.read_csv(os.path.join(base,'places_nyc_tracts.csv'))
print('\nSource columns asthma/pop relevant')
print(d[['stateabbr','countyname','tractfips','totalpopulation','casthma_crudeprev','casthma_crude95ci']].head().to_string(index=False))
