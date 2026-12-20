import pandas as pd, geopandas as gpd, pathlib, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); t=gpd.read_file(D/'tracts_pa.gpkg'); a=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str})
print('county tract rows:'); c=t[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='027')]; print(len(c),c[['GEOID','NAME','INTPTLAT','INTPTLON']].head(10).to_string(index=False));
print('tract keys',c.GEOID.nunique(),c.GEOID.dtype,'ACS match',a.GEOID.astype(str).str.zfill(11).isin(c.GEOID.astype(str).str.zfill(11)).sum())
print('hospital status PA',h[h.state=='PA'].shape, h[h.state=='PA'].status.value_counts(dropna=False).to_dict()); print('PA open rows',len(h[(h.state=='PA')&(h.status=='OPEN')]), 'bad coords',h[['latitude','longitude']].isna().any(axis=1).sum()); print(h[(h.state=='PA')&(h.status=='OPEN')][['hospital_id','name','county','latitude','longitude','status']].head(10).to_string(index=False))
print('ACS Centre matches',a[(a.state==42)&(a.county==27)][['GEOID','NAME','total_population_est']].to_string(index=False))
