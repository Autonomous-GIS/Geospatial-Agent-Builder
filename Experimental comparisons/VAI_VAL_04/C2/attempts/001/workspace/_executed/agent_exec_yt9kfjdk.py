import os,pandas as pd,pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_pa.csv',dtype=str)
print(a[['state','county','GEOID']].tail(10).to_string(index=False)); print(a[a.GEOID.str.startswith('42003')][['NAME','state','county','GEOID','total_population_est']].head(3).to_string(index=False)); print(a.county.value_counts().sort_index().head(10))
