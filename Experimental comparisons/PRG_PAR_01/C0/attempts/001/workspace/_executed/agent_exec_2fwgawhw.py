import pandas as pd, os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
w=h[h.state.eq('WA')]
print(w.shape); print(w.status.value_counts(dropna=False)); print(w.groupby(['state','county','status']).size().to_string()); print(w[['name','county','latitude','longitude','status','type']].head(12).to_string(index=False))