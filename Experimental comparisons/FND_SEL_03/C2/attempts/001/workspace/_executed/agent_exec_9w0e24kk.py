import os, pathlib, pandas as pd, geopandas as gpd
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(b/'hospitals.csv',dtype={'county_fips':'string'})
# inspect records in PA and Centre county, open
pa=h[h.state.eq('PA')].copy(); print('PA hospitals',len(pa),'statuses',pa.status.value_counts(dropna=False).to_dict())
print('PA open',len(pa[pa.status.eq('OPEN')]))
print(pa[pa.county.str.contains('Centre',case=False,na=False)].to_string(index=False))
c=gpd.read_file(b/'counties.geojson'); print(c[c.GEOID.astype(str).str.zfill(5).eq('42027')][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
a=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); print('ACS county',a[a.GEOID.str.startswith('42027')].shape); print(a[a.GEOID.str.startswith('42027')][['NAME','total_population_est','GEOID']].to_string(index=False))
