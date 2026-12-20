import os,pandas as pd,numpy as np
from pathlib import Path
p=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',parse_dates=['date_local']); f=p[p.state_fips.eq(12)]
print('FL missing',f.isna().sum().to_dict(),'negative n',int((f.pm25_daily_mean<0).sum()),'negative by duration',f.loc[f.pm25_daily_mean<0,'sample_duration'].value_counts().to_dict())
print('FL pm desc',f.pm25_daily_mean.describe(percentiles=[.01,.5,.95,.99]).to_dict(),'max row',f.loc[f.pm25_daily_mean.idxmax()].to_dict())
print('observation_count',f.observation_count.describe().to_dict(),'duration and site count',f.groupby('sample_duration').site_num.nunique().to_dict())
print('block site-year summary sites per county',pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'fl_evidence_coverage.csv')[['county_name','block24_sites_2023','block24_sites_2024']].query('block24_sites_2023>0 or block24_sites_2024>0').to_string(index=False))
