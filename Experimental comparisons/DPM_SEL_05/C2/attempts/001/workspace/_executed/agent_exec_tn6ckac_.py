import pandas as pd, geopandas as gpd, json, os, numpy as np
from pathlib import Path
inp=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(inp/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'},low_memory=False)
raw['source_row_num']=np.arange(1,len(raw)+1)
expected=raw[(raw.state_fips=='42') & raw.date_local.between('2024-01-01','2024-12-31')].copy()
out=pd.read_csv(ws/'observations.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'})
print('Selected expected vs output IDs/rows:',len(expected),len(out),expected.source_row_num.tolist()==out.source_row_num.tolist())
for c in ['state_fips','county_fips','site_num','poc','date_local','units','sample_duration']:
 print(c,'equal',expected[c].reset_index(drop=True).astype(str).equals(out[c].reset_index(drop=True).astype(str)))
for c in ['latitude','longitude','pm25_daily_mean','observation_count']:
 a=pd.to_numeric(expected[c],errors='coerce').to_numpy(); b=pd.to_numeric(out[c],errors='coerce').to_numpy()
 print(c,'max abs diff',np.nanmax(np.abs(a-b)))
sites=gpd.read_file(ws/'sites.gpkg')
print('site GPKG columns',sites.columns.tolist(),'rows',len(sites),'crs',sites.crs,'geomnull',sites.geometry.isna().sum())
print('id duplicated',sites.site_id.duplicated().sum(),'padded FIPS okay',((sites.state_fips.str.len()==2)&(sites.county_fips.str.len()==3)).all())
print('note words',len((ws/'decision_note.md').read_text().split()))