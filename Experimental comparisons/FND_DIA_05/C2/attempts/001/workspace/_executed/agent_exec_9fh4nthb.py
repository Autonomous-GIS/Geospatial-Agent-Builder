import os,pathlib,pandas as pd,json
try:
 from shapely.geometry import shape,Point
except Exception as e: print('shapely unavailable',e); raise SystemExit
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'pm25_daily.csv'); w=d[(d.state_fips==53)&d.date_local.str.startswith('2024')&d.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
sites=w[['county_fips','site_num','latitude','longitude']].drop_duplicates(); print('physical IDs',sites.groupby(['county_fips','site_num']).ngroups,'coordinate combos',sites.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().max())
g=json.load(open(base/'counties.geojson')); features=[f for f in g['features'] if f['properties'].get('STATEFP')=='53']; geos={int(f['properties']['COUNTYFP']):shape(f['geometry']) for f in features};
checks=[]
for r in sites.drop_duplicates(['county_fips','site_num']).itertuples():
 checks.append((r.county_fips,r.site_num,geos.get(r.county_fips,shape({'type':'Polygon','coordinates':[]})).covers(Point(r.longitude,r.latitude))))
print('site coords intersect reported county',sum(x[2] for x in checks),'/',len(checks),'outside', [x[:2] for x in checks if not x[2]])
