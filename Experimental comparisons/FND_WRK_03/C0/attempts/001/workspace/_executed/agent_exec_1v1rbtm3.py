import pandas as pd, os
p=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(p+'/acs_pa.csv'); print(a.GEOID.dtype,a.total_population_est.isna().sum(),a.total_population_est.sum()); print(a.GEOID.astype(str).str.len().value_counts()); print(a.groupby('state').size())
