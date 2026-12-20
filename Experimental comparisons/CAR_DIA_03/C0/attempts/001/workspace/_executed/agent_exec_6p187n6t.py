import pandas as pd, json, os, importlib.util
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/hospitals.csv'); s=d[(d.state=='TX')&(d.county_fips==48201)]
o=s[s.status.eq('OPEN')].copy(); groups=o.groupby(['latitude','longitude']).size().sort_values(ascending=False)
print('harris',len(s),'open',len(o),'distinct coords',len(groups),'shared groups',sum(groups>1),'facilities in shared groups',groups[groups>1].sum(),'max',groups.max())
print('shared groups details')
for (lat,lon), n in groups[groups>1].items():
 print(n,lat,lon, '; '.join(o[(o.latitude==lat)&(o.longitude==lon)].name.astype(str)))
print('libs')
for m in ['geopandas','shapely','matplotlib','contextily','plotly','fiona','pyproj']:
 print(m, bool(importlib.util.find_spec(m)))
