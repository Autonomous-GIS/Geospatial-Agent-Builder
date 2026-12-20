import os, pandas as pd, numpy as np, geopandas as gpd, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
pm=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local'])
print('pm dimensions dates',len(pm),pm.date_local.min(),pm.date_local.max())
print('WA rows',pm.state_fips.astype(str).str.zfill(2).eq('53').sum())
wa=pm[pm.state_fips.astype(str).str.zfill(2).eq('53')]
print('WA county counts',wa.county_fips.astype(str).str.zfill(3).value_counts().head(15).to_dict())
king=pm[(pm.state_fips.astype(str).str.zfill(2)=='53')&(pm.county_fips.astype(str).str.zfill(3)=='033')]
print('king rows',len(king),'years',king.date_local.dt.year.value_counts().sort_index().to_dict())
print('King sites',king.groupby(['site_num','poc','latitude','longitude']).agg(rows=('date_local','size'),min=('date_local','min'),max=('date_local','max'),obs=('observation_count','sum'),units=('units','nunique'),dur=('sample_duration','unique')).to_string())
print('2024',len(king[king.date_local.dt.year==2024]))
with rasterio.open(D/'landcover_wa.tif') as r:
 a=r.read(1); vals,cnt=np.unique(a,return_counts=True); print('raster vals',dict(zip(vals.tolist(),cnt.tolist())))
acs=pd.read_csv(D/'acs_wa.csv',dtype={'GEOID':str,'state':str,'county':str}); print('acs rows',len(acs),'King rows',((acs.state.astype(str).str.zfill(2)=='53')&(acs.county.astype(str).str.zfill(3)=='033')).sum())
print('ACS geoids sample',acs.GEOID.head(),acs.dtypes.to_dict())