import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv');
print(h.status.value_counts(dropna=False).head(20)); print('states',h.state.value_counts().head()); wa=h[h.state.eq('WA')]; print('WA',wa.shape,wa.county.value_counts().head(12)); print(wa[wa.county_fips.astype(str).str.contains('53033')].head().to_string(index=False));
print('FIPS types',wa.county_fips.head().tolist(),wa.county_fips.dtype)
print('sources WA',wa.source.value_counts().to_dict());
tract=gpd.read_file(D+'/tracts_wa.gpkg'); king=tract[(tract.STATEFP=='53')&(tract.COUNTYFP=='033')]; print('King tracts',len(king),king.GEOID.min(),king.GEOID.max()); acs=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); ak=acs[acs.GEOID.str.startswith('53033')]; print('acs king',len(ak),ak.total_population_est.sum())
print('King hospital records',h[h.county_fips.astype(str).str.replace('.0','',regex=False).str.zfill(5).eq('53033')].shape)
print('king location',h[(h.state=='WA')&(h.county=='King')][['hospital_id','name','county_fips','latitude','longitude','status','type']].to_string(index=False))