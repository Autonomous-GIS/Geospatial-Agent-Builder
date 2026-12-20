import pandas as pd, geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv')
print(h[h.state.eq('PA')].shape, h[h.state.eq('PA')].status.value_counts(dropna=False).to_dict())
pa=h[h.state.eq('PA') & h.status.eq('OPEN')]
print('open',len(pa),'counties',pa.county.value_counts().to_dict())
print('Centre matches',pa[(pa.county.eq('Centre')) | (pa.county_fips.eq(42027))][['hospital_id','name','county','county_fips','latitude','longitude','type','status']].to_string(index=False))
tr=gpd.read_file(D+'/tracts_pa.gpkg')
cent=tr[(tr.STATEFP=='42') & (tr.COUNTYFP=='027')].copy()
print('tracts',len(cent),cent[['GEOID','NAME','INTPTLAT','INTPTLON']].to_string(index=False))
print('PA coords ranges',pa.latitude.min(),pa.latitude.max(),pa.longitude.min(),pa.longitude.max())