import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'); d=pd.read_csv(p)
print(d.dtypes); print(d[['state','county']].drop_duplicates().tail(10).to_string(index=False)); print(d[d.NAME.str.contains('Centre County')].head().to_string(index=False)); print(d[d.county==27].head().to_string(index=False))