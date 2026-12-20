import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); print(h[(h.hospital_id.isin([21916686,19316823,20116828,22916803]))][['hospital_id','name','state','county','latitude','longitude','type','status','beds']].to_string(index=False))
