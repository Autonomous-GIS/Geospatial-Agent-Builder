import pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR'];h=pd.read_csv(p+'/hospitals.csv');
print(h.state.value_counts(dropna=False).head(20));print('Arizona rows',len(h[h.state.astype(str).str.upper().isin(['AZ','ARIZONA'])]));
ha=h[h.state.astype(str).str.upper().isin(['AZ','ARIZONA'])]
print(ha.status.value_counts(dropna=False));print(ha.county.value_counts(dropna=False).head(20)); print(ha[['latitude','longitude','beds']].describe()); print('bed null',ha.beds.isna().sum())
print('all status', h.status.value_counts(dropna=False).head(20))
