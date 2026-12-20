import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(w/'results.csv')
print('rows/unique',len(r),r.GEOID.nunique(),'columns',r.columns.tolist())
print('counts crosstab\n',pd.crosstab(r.open_hospitals_within_5km,r.open_hospitals_within_10km).to_string())
print('summary', { 'positive5':int((r.open_hospitals_within_5km>0).sum()),'positive10':int((r.open_hospitals_within_10km>0).sum()),'zero5_positive10':int(r.zero_to_positive_5km_to_10km.sum()),'stillzero10':int((r.open_hospitals_within_10km==0).sum()),'countsum5':int(r.open_hospitals_within_5km.sum()),'countsum10':int(r.open_hospitals_within_10km.sum()),'increased':int((r.increase_10km_minus_5km>0).sum()),'delta_total':int(r.increase_10km_minus_5km.sum()),'flag anomalies':int(((r.open_hospitals_within_5km==0)&(r.open_hospitals_within_10km>0) != r.zero_to_positive_5km_to_10km).sum())})
print('transition count values',r.loc[r.zero_to_positive_5km_to_10km,'open_hospitals_within_10km'].value_counts().to_dict())
print('sample transitions',r.loc[r.zero_to_positive_5km_to_10km,['GEOID','open_hospitals_within_5km','open_hospitals_within_10km']].head(4).to_dict('records'))
