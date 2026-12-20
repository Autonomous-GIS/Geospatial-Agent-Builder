import os, json, numpy as np, pandas as pd
from pathlib import Path
import geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
e=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); t=gpd.read_file(D/'epa_2024_training_sites.gpkg')
# state code from first two digits of AQS site id
for z,n in [(e,'all'),(t,'train')]:
 z['state_fips']=z.site_id.str[:2]
 print('\n',n,'counts',z.state_fips.value_counts().sort_index().to_dict())
 print('dups IDs',z.site_id.duplicated().sum(),'missing',z.isna().sum().to_dict(),'range',z.pm25_ug_m3.min(),z.pm25_ug_m3.max(),'mean/median/sd',z.pm25_ug_m3.mean(),z.pm25_ug_m3.median(),z.pm25_ug_m3.std())
 print('quantiles',z.pm25_ug_m3.quantile([0,.1,.25,.5,.75,.9,1]).to_dict())
 print('by state\n',z.groupby('state_fips').pm25_ug_m3.agg(['count','mean','median','min','max','std']).round(3).to_string())
 print('lowest\n',z.nsmallest(5,'pm25_ug_m3')[['site_id','pm25_ug_m3','latitude','longitude']].to_string(index=False))
 print('highest\n',z.nlargest(6,'pm25_ug_m3')[['site_id','pm25_ug_m3','latitude','longitude']].to_string(index=False))
print('\nTRAIN NOT MATCH?',set(t.site_id)-set(e.site_id),'holdout n',len(set(e.site_id)-set(t.site_id)))
print('holdout records\n',e[~e.site_id.isin(t.site_id)].sort_values('pm25_ug_m3')[['site_id','pm25_ug_m3','latitude','longitude']].to_string(index=False))
