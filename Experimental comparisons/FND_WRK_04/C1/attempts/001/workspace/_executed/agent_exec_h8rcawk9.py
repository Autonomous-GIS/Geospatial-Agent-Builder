import os,pandas as pd,numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']);out=Path(os.environ['AGENT_WORKSPACE']); regional=pd.read_csv(out/'regional_change.csv')
# Robustness across method-specific state deltas
wide=regional.pivot(index='method',columns='state',values='change_2024_minus_2023_ug_m3');wide['PA_minus_WA_change']=wide['Pennsylvania']-wide['Washington'];print(wide[['PA_minus_WA_change']].to_string());print('range',wide.PA_minus_WA_change.min(),wide.PA_minus_WA_change.max())
# get detailed data QC and bootstrap
D=pd.read_csv(base/'pm25_daily.csv');D['date']=pd.to_datetime(D.date_local);D['year']=D.date.dt.year
print('units',D.units.unique(),'durations',D.sample_duration.value_counts().to_dict())
for st in [42,53]:
 z=D[(D.state_fips==st)&D.year.isin([2023,2024])]
 print(st,'raw rows',z.groupby('year').size().to_dict(),'negative source',int((z.pm25_daily_mean<0).sum()),'site county count',z[['county_fips','site_num']].drop_duplicates().shape[0])
