import pandas as pd, numpy as np, os, json
from pathlib import Path
from scipy.stats import pearsonr, spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['datetime','date'])
s=pd.read_csv(D/'hydrology_daily_simulation.csv',parse_dates=['datetime'])
print('Gauge site ids',g.site_no.unique(),'agency',g.agency_cd.unique(),'quality codes',g['119618_00060_00003_cd'].value_counts().to_dict())
print('Gauge vars missing',g.isna().sum().to_dict())
print('Gauge date range',g.datetime.min(),g.datetime.max(),'unique dates',g.datetime.nunique(),'daily gaps',g.datetime.sort_values().diff().value_counts().head().to_dict())
print('Sim date range',s.datetime.min(),s.datetime.max(),'n',len(s),'missing',s.isna().sum().to_dict(),'duplicates',s.datetime.duplicated().sum())
print('obs match gauge?',s.merge(g[['datetime','discharge_cfs']],on='datetime',how='outer',indicator=True).query('_merge != "both"').shape)
m=s.merge(g[['datetime','discharge_cfs']],on='datetime',how='outer',suffixes=('_simfile','_gauge'),indicator=True)
print('obs diff source max', (m.observation_cfs-m.discharge_cfs).abs().max())
print('merge status',m._merge.value_counts().to_dict())
print('head',s.head(8).to_string(index=False))
