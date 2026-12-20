import geopandas as gpd,pandas as pd,os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(r/'tracts_wa.gpkg',layer='tracts')
a=pd.read_csv(r/'acs_wa.csv',dtype={'GEOID':str})
h=pd.read_csv(r/'hospitals.csv')
print('tract rows',len(t),'crs',t.crs,'cols',t.columns.tolist(),'types',t.geom_type.value_counts().to_dict(),'bounds',t.total_bounds,'null geo',t.geometry.isna().sum(),'invalid',(~t.geometry.is_valid).sum())
print(t.head(2).drop(columns='geometry').to_string(index=False))
print('acs',len(a),'GEOID unique',a.GEOID.nunique(),'nulls',a.isna().sum().to_dict());print('county King',a[a.county.astype(str).str.zfill(3)=='033'].shape)
print('hospital rows',len(h),'states',h.state.value_counts().head().to_dict(),'statuses',h.status.value_counts(dropna=False).to_dict(),'coords null',h[['latitude','longitude']].isna().any(axis=1).sum())
print('WA hospital status counts',h[h.state.eq('WA')].status.value_counts(dropna=False).to_dict())
print('WA hospital types',h[h.state.eq('WA')].type.value_counts(dropna=False).to_dict())
print('WA county',h[h.state.eq('WA')].county.nunique())