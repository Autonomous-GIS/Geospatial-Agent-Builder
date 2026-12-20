import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); x=h[(h.state=='TX') & (h.county.str.upper()=='TRAVIS') & (h.status.str.upper()=='OPEN')].copy()
print(len(x),x.hospital_id.nunique(),x[['county_fips','latitude','longitude']].head())
# bounds plus 5km expansion, conservative degrees
print(x.longitude.min(),x.longitude.max(),x.latitude.min(),x.latitude.max())
