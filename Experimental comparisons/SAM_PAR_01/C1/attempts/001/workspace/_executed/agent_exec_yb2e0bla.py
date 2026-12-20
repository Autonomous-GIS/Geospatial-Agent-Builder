import pandas as pd,os
r=os.environ['AGENT_DATA_DIR'];a=pd.read_csv(os.path.join(r,'acs_fl.csv'),dtype={'GEOID':str})
print(a[['state','county','GEOID','NAME']].tail(3).to_string(index=False)); print(a.state.unique()[:5],a.county.unique()[:10]); print(a[a.NAME.str.contains('Miami-Dade')].shape, a[a.NAME.str.contains('Miami-Dade')][['GEOID','NAME']].head().to_string(index=False))