import pandas as pd, geopandas as gpd, pathlib, os, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); c=gpd.read_file(D/'counties.geojson')
print('states',h.state.value_counts(dropna=False).head(12).to_dict(), 'unique',h.state.nunique())
print('status',h.status.value_counts(dropna=False).to_dict())
p=c[c.GEOID.astype(str).str.zfill(5)=='04019']
print('pima rows',len(p),p[['GEOID','NAME','CENSUSAREA']].to_dict('records'), 'bounds',p.total_bounds)
print('coord bounds',h[['longitude','latitude']].describe().to_dict())
print('county hospitals',h[(h.state=='AZ')&(h.county_fips==4019)].shape[0])
print('near-ish AZ or any',h[(h.longitude.between(-112.7,-110.5))&(h.latitude.between(31.2,33.0))][['hospital_id','name','state','county','status','latitude','longitude']].to_string(index=False))