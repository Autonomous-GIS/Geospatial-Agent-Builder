import os,json,pandas as pd,numpy as np, pathlib,hashlib
from shapely.geometry import shape,Point
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(base/'pm25_daily.csv'); cols=list(raw.columns)
geo=json.loads((base/'counties.geojson').read_text()); feat=[f for f in geo['features'] if f['properties']['GEOID']=='42003'][0]
sub=raw.loc[(raw.state_fips==42)&(raw.county_fips==3)].copy();sub.date_local=pd.to_datetime(sub.date_local);sub=sub[sub.date_local.ge('2024-01-01')&sub.date_local.lt('2025-01-01')].copy()
print('source columns',cols,'target rows',len(sub),'date bounds',sub.date_local.min().date(),sub.date_local.max().date(),'duration',sub.sample_duration.value_counts().to_dict(),'units',sub.units.unique().tolist(),'nulls',int(sub.isna().sum().sum()),'finite?',bool(np.isfinite(sub.pm25_daily_mean).all()),'negative/zero',int((sub.pm25_daily_mean<0).sum()),int((sub.pm25_daily_mean==0).sum()))
# Independent denominator/count
uniq=sub.groupby('site_num').date_local.nunique().sort_index()
out=pd.read_csv(w/'site_summary.csv').set_index('site_num').sort_index()
print('independent distinct-day counts',uniq.to_dict(),'match',bool(np.array_equal(uniq.to_numpy(),out.observed_days.to_numpy())))
print('rows = site-date choices + alternative reports',len(sub),int(out.selected_daily_values.sum()),int(out.unselected_duplicate_site_date_rows.sum()))
print('crs',geo.get('crs'))
# Verify coordinates and finite PM values / geometry
coords=sub.groupby('site_num')[['latitude','longitude']].nunique(); geom=shape(feat['geometry']); contains={int(s):bool(geom.covers(Point(float(v.longitude),float(v.latitude)))) for s,v in sub.groupby('site_num')[['longitude','latitude']].first().iterrows()}
print('coords stable',bool((coords==1).all().all()),'all in polygon',all(contains.values()),'per-site',contains)
# Explicit duplicate hand-check
z=sub[(sub.site_num==2)&(sub.date_local==pd.Timestamp('2024-01-01'))][['poc','sample_duration','observation_count','pm25_daily_mean']]
print('example repeated site-day',z.to_dict('records'))
print('note words',len((w/'decision_note.md').read_text().split()),'program compile exists', (w/'analysis.py').exists())