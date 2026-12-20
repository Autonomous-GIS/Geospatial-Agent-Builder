import os,pandas as pd, geopandas as gpd,pathlib
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); t=gpd.read_file(D/'tracts_fl.gpkg')
mi=h[(h.state=='FL')&(h.county_fips==12086)]
print('Miami-Dade facility records',len(mi),'unique IDs',mi.hospital_id.nunique(),'duplicate IDs',mi.hospital_id.duplicated().sum())
print('type/status'); print(mi.groupby(['type','status'],dropna=False).size().to_string())
print('duplicate coordinates',mi.duplicated(['latitude','longitude']).sum(),'records missing coords',mi[['latitude','longitude']].isna().any(axis=1).sum())
tract=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')]
print('tracts Miami Dade',len(tract),'unique GEOID',tract.GEOID.nunique(),'tract geoms valid',tract.geometry.is_valid.sum())
print('tract geography bounds',tract.total_bounds)
print('tract intpoint ranges',tract.INTPTLAT.astype(float).min(),tract.INTPTLAT.astype(float).max(),tract.INTPTLON.astype(float).min(),tract.INTPTLON.astype(float).max())
print('types/facilities short'); print(mi[['hospital_id','name','type','status','beds','latitude','longitude']].to_string(index=False))