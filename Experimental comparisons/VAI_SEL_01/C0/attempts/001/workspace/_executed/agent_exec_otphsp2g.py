import pandas as pd, numpy as np, geopandas as gpd, os
root=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(root+'/hospitals.csv'); t=gpd.read_file(root+'/tracts_az.gpkg')
az=h[h.state.eq('AZ')].copy(); op=az[az.status.eq('OPEN')].copy()
mar=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy()
print('tract',len(mar),'hospital AZ',len(az),'open',len(op),'acute open',sum(op.type.eq('GENERAL ACUTE CARE')),'missing coordinates',op[['latitude','longitude']].isna().any(axis=1).sum(),'unique IDs',op.hospital_id.nunique())
print('population',pd.read_csv(root+'/county_population.csv').query('GEOID==4013').to_dict('records'))
print('point ranges',op.latitude.min(),op.latitude.max(),op.longitude.min(),op.longitude.max())
