import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_fl.csv'); p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); c=gpd.read_file(r/'counties.geojson')
print('ACS count checks',{'below>universe':int((a.below_poverty_est>a.poverty_universe_est).sum()),'universe>total':int((a.poverty_universe_est>a.total_population_est).sum()),'negative':int((a[['total_population_est','poverty_universe_est','below_poverty_est']]<0).any(axis=1).sum()),'null':a.isna().sum().to_dict(),'dup county tract':int(a.duplicated(['state','county','tract']).sum())})
print('county aggregates count',a.groupby(['state','county']).agg(tracts=('GEOID','size'),pop=('total_population_est','sum'),universe=('poverty_universe_est','sum'),below=('below_poverty_est','sum')).describe().to_string())
print('geometry CRS, Florida count',c.crs,len(c[c.STATEFP.astype(str).str.zfill(2)=='12']))
print('gpkg layers',gpd.list_layers(r/'tracts_fl.gpkg'))
