import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); print(a.GEOID.dtype, a.GEOID.head().tolist());
for f in ['county_population.csv']:
 x=pd.read_csv(D+'/'+f); print(x[x.GEOID.astype(str).isin(['53033','53053'])].to_string(index=False))
ct=pd.read_json(D+'/counties.geojson'); print(ct[(ct.GEOID.astype(str).isin(['53033','53053']))][['GEOID','NAME','CENSUSAREA']].to_string(index=False))