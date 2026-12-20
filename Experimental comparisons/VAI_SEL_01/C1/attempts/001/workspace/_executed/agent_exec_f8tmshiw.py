import pandas as pd, geopandas as gpd, numpy as np, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv');
print(h.state.value_counts().head(10).to_dict()); az=h[h.state.eq('AZ')]; print('AZ rows',len(az), az.status.value_counts(dropna=False).to_dict()); print(az.type.value_counts().to_dict()); print('duplicate IDs',h.hospital_id.duplicated().sum(),'AZ invalid coords',(~az.latitude.between(31,37)|~az.longitude.between(-115,-108)).sum());
ct=gpd.read_file(D+'/counties.geojson'); print(ct[ct.GEOID.astype(str).eq('04013')][['GEOID','NAME','LSAD']].to_string(index=False));
pop=pd.read_csv(D+'/county_population.csv',dtype={'GEOID':str}); print(pop[pop.GEOID.eq('4013')].to_string(index=False));