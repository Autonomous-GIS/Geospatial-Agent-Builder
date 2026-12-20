import os,pandas as pd, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv'),low_memory=False)
wa=h[(h.state=='WA')&(h.status=='OPEN')]
valid=wa.latitude.between(-90,90)&wa.longitude.between(-180,180)
print('WA OPEN',len(wa),'with valid coords',int(valid.sum()),'coordinate missing',int((~valid).sum()),'bed missing',int(wa.beds.isna().sum()),'negative',int((wa.beds<0).sum()),'bed zero',int((wa.beds==0).sum()))
print('tract CRS',gpd.read_file(os.path.join(D,'tracts_wa.gpkg'),rows=1).crs)
a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':str})
print('acs king population total',a.loc[a.GEOID.str.startswith('53033'),'total_population_est'].sum(), 'zero pop',sum(a.loc[a.GEOID.str.startswith('53033'),'total_population_est']==0),'missing',a.loc[a.GEOID.str.startswith('53033'),'total_population_est'].isna().sum())
