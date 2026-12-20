import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv')
print('county tx harris',h[(h.state=='TX') & (h.county.str.upper()=='HARRIS')].shape)
print(h[(h.state=='TX') & (h.county.str.upper()=='HARRIS')][['hospital_id','name','latitude','longitude','status','type']].head(12).to_string(index=False))
c=gpd.read_file(p+'/counties.geojson'); print(c[c.NAME.str.upper()=='HARRIS'][['GEOID','STATEFP','NAME','CENSUSAREA']].to_string(index=False)); print(c[c.NAME.str.upper()=='HARRIS'].STATEFP.unique())