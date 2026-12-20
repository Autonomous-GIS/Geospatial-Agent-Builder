import pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(os.path.join(D,'hospitals.csv')); print(h.state.value_counts().head()); k=h[(h.state=='WA')&(h.county_fips.astype(str).str.zfill(5)=='53033')]; print('king',k.shape); print(k[['hospital_id','name','county','latitude','longitude','type','status']].to_string(index=False)); print('\nWA status',h[h.state=='WA'].status.value_counts(dropna=False)); print('fips vals',h[h.state=='WA'].county_fips.head())
