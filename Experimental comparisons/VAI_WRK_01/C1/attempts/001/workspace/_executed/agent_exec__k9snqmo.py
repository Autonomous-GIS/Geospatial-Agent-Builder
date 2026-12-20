import pandas as pd, geopandas as gpd, os, numpy as np
root=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(root+'/hospitals.csv'); h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce').astype('Int64')
acute=h[(h.status=='OPEN') & h.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
print('acute count statewide',len(acute),'missing beds',acute.beds.isna().sum())
print('county row population',pd.read_csv(root+'/county_population.csv',dtype={'GEOID':str}).query("GEOID=='48453'").to_dict('records'))
print('Travis acute:',acute[acute.county_fips==48453][['hospital_id','name','type','beds','latitude','longitude']].to_string(index=False))
acs=pd.read_csv(root+'/acs_tx.csv',dtype={'GEOID':str}); a=acs[acs.GEOID.str.startswith('48453')]; print('ACS tract rows',len(a),'pop sum',a.total_population_est.sum(),'nulls',a.total_population_est.isna().sum())
geo=gpd.read_file(root+'/tracts_tx.gpkg',where="STATEFP='48' AND COUNTYFP='453'"); print('tracts',len(geo),geo.crs); print(geo.total_bounds)
