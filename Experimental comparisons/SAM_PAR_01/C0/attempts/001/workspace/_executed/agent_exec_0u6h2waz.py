import os,pandas as pd,geopandas as gpd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); x=h[(h.county_fips==12086)&(h.status=='OPEN')].copy()
print(len(x),x.hospital_id.nunique(),x[['latitude','longitude']].isna().sum().to_dict());print('duplicate coord',x.duplicated(['latitude','longitude']).sum());print('types',x.type.value_counts().to_dict());
t=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_fl.gpkg'); print('geoid dup',t.GEOID.duplicated().sum(),'invalid',t.geometry.is_valid.sum(),len(t)); print(t[t.COUNTYFP=='086'][['GEOID','INTPTLAT','INTPTLON']].isna().sum())