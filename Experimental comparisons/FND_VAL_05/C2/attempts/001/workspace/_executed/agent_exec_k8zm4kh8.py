import pandas as pd, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',low_memory=False); t=gpd.read_file(r/'tracts_wa.gpkg'); c=gpd.read_file(r/'counties.geojson'); a=pd.read_csv(r/'acs_wa.csv',dtype={'GEOID':str})
print('hospitals',len(h),'statuses',h.status.value_counts(dropna=False).to_dict(),'state top',h.state.value_counts().head(10).to_dict())
print('WA status',h[h.state.eq('WA')].status.value_counts(dropna=False).to_dict())
print('WA counties',h[h.state.eq('WA')].county.nunique(),'WA hospitals',len(h[h.state.eq('WA')]))
print('king county rows',h[(h.state.eq('WA')) & (h.county.str.upper()=='KING')].shape[0]); print(h[(h.state.eq('WA')) & (h.county.str.upper()=='KING')].groupby('status').size().to_dict())
print('all WA open',h[(h.state.eq('WA')) & (h.status.eq('OPEN'))].shape[0]); print('King county fips', h[(h.state.eq('WA')) & (h.county.str.upper()=='KING')].county_fips.value_counts().to_dict())
print('county king matches',c[(c.STATEFP=='53')&(c.COUNTYFP=='033')][['GEOID','NAME']].to_dict('records'))
print('tracts King',len(t[(t.STATEFP=='53') & (t.COUNTYFP=='033')]))
print('acs county 33',a[(a.state.astype(str).str.zfill(2)=='53') & (a.county.astype(str).str.zfill(3)=='033')].shape,'acs geoid duplicate',a.GEOID.duplicated().sum())
print('tracts king key types',t.GEOID.dtype,'acs',a.GEOID.dtype)
# close counties opened at coordinates within buffers? geographic extent
