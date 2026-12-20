import os, pandas as pd, geopandas as gpd, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
pm=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local'])
print('pm rows',len(pm),'years',pm.date_local.dt.year.value_counts().sort_index().to_dict(),'states',pm.state_fips.value_counts().head().to_dict(),'units',pm.units.value_counts().to_dict(),'duration',pm.sample_duration.value_counts().head().to_dict())
x=pm[(pm.state_fips==53)&(pm.county_fips==33)&(pm.date_local.dt.year==2024)]
print('King 2024 rows',len(x),'sites',x.site_num.nunique(),'POCs',x[['site_num','poc']].drop_duplicates().shape[0], 'dates',x.date_local.min(),x.date_local.max())
print('per site\n',x.groupby(['site_num','latitude','longitude']).agg(rows=('date_local','size'),pocs=('poc','nunique'),days=('date_local','nunique'),start=('date_local','min'),end=('date_local','max'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median')).to_string())
acs=pd.read_csv(D/'acs_wa.csv',dtype={'GEOID':str})
print('acs rows',len(acs),'dups',acs.GEOID.duplicated().sum(),'pop null',acs.total_population_est.isna().sum(),'King',len(acs[acs.GEOID.str.startswith('53033')]),acs[acs.GEOID.str.startswith('53033')].total_population_est.sum())
