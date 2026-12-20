import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); a=pd.read_csv(r/'acs_fl.csv'); c=gpd.read_file(r/'counties.geojson')
fl=p[p.state_fips.eq(12)].copy(); cf=c[(c.STATEFP.astype(str).str.zfill(2)=='12')].copy();
pts=gpd.GeoDataFrame(fl,geometry=gpd.points_from_xy(fl.longitude,fl.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,cf[['GEOID','COUNTYFP','NAME','geometry']],how='left',predicate='within')
print('matched row pct',round(j.GEOID.notna().mean(),5),'unique sites matched',j[['county_fips','site_num','GEOID']].drop_duplicates().shape[0], 'mismatches',((j.COUNTYFP.astype(float)!=j.county_fips)&j.GEOID.notna()).sum(),'unmatched',j.loc[j.GEOID.isna(),['county_fips','site_num']].drop_duplicates().to_dict('records'))
print('spatial county sitecount',j.drop_duplicates(['county_fips','site_num']).groupby(['county_fips','NAME']).size().to_dict())
print('all state county ids match',set(cf.COUNTYFP.astype(int))==set(range(1,68)))
print('PM row/site/multi info',len(fl),fl.groupby(['county_fips','site_num']).ngroups,fl[['county_fips','site_num','poc']].drop_duplicates().shape[0])
for d in ['1 HOUR','24 HOUR','24-HR BLK AVG']:
 x=fl[fl.sample_duration.eq(d)]
 print(d,'rows',len(x),'site/day unique',x[['county_fips','site_num','date_local']].drop_duplicates().shape[0],'site/POC/day dupes',x.duplicated(['county_fips','site_num','poc','date_local']).sum(), 'dates/site avg',x.groupby(['county_fips','site_num']).date_local.nunique().describe().to_dict())
print('24hr by years/counties')
x=fl[fl.sample_duration.ne('1 HOUR')]; print(pd.crosstab(x.county_fips,x.date_local.dt.year).to_string())
print('Poverty estimates rows per county',a[a.state.eq(12)].groupby('county').size().describe().to_dict())
print('ACS geographic key match',len(set(a.GEOID.astype(str).str[:5])), sorted(a.GEOID.astype(str).str[:5].unique())[:3])
