import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
w=pd.read_csv(base/'pm25_daily.csv')
w=w[(w.state_fips==53)&w.date_local.str.startswith('2024')].copy()
w['county_fips']=w.county_fips.astype(int).astype(str).str.zfill(3)
geo=gpd.read_file(base/'counties.geojson')
geo['GEOID']=geo['GEOID'].astype(str).str.zfill(5)
wa=geo[geo.GEOID.str.startswith('53')].copy()
print('geo',geo.crs,wa.crs,len(wa),'valid',wa.geometry.is_valid.all())
print('county codes records',sorted(w.county_fips.unique()),'geo', sorted(wa.GEOID.str[-3:].tolist()))
print('records dates invalid',pd.to_datetime(w.date_local,errors='coerce').isna().sum())
print('all exact key dups',w.duplicated(['county_fips','site_num','poc','date_local','sample_duration']).sum())
print('locations unique coords by site',w.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().to_dict())
# spatial check unique site point against its FIPS polygon
pts=w.drop_duplicates(['county_fips','site_num'])[['county_fips','site_num','latitude','longitude']].copy()
pts=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.longitude,pts.latitude),crs='EPSG:4326').to_crs(wa.crs)
pgeom=wa.set_index(wa.GEOID.str[-3:]).geometry
check=[]
for r in pts.itertuples():
 geom=pgeom.get(r.county_fips)
 check.append(geom is not None and geom.covers(r.geometry))
print('unique site coords',len(pts),'within own fips polygons',sum(check),'outside',len(check)-sum(check))
# ranking pooled vs 24 blk only
w['pm25_daily_mean']=pd.to_numeric(w.pm25_daily_mean)
for desc,g in [('all',w),('24blk',w[w.sample_duration=='24-HR BLK AVG']),('1hour',w[w.sample_duration=='1 HOUR']),('24hour',w[w.sample_duration=='24 HOUR'])]:
 a=g.groupby('county_fips').pm25_daily_mean.max().sort_values(ascending=False)
 print('\n',desc,'ncounty',len(a)); print(a.head(12).to_string())
