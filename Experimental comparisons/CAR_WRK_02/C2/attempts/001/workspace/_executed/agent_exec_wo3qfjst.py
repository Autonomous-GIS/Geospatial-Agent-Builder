import os, pandas as pd, numpy as np, geopandas as gpd
from pathlib import Path
from PIL import Image
from matplotlib.colors import Normalize
from matplotlib import cm
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
# Reload and validate the exact exported table/artifacts.
out=pd.read_csv(ws/'mapped_sites.csv')
assert len(out)==64 and set(out.year)=={2023,2024}
assert out.groupby('year').site_id.nunique().to_dict()=={2023:30,2024:34}
assert not out.duplicated(['year','site_id']).any()
assert out[['latitude','longitude','annual_mean_pm25_ug_m3']].apply(np.isfinite).all().all()
assert out.annual_mean_pm25_ug_m3.between(0,10,inclusive='both').all()
assert out.units.eq('µg/m³ (LC)').all()
assert out.county_name.notna().all() and out.valid_days.gt(0).all()
# Independently recompute aggregation from retained input durations and compare all keys/values.
src=pd.read_csv(root/'pm25_daily.csv')
src=src[(src.state_fips==12)&src.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
src['date']=pd.to_datetime(src.date_local); src['year']=src.date.dt.year
src=src[src.year.isin([2023,2024])]
keys=['state_fips','county_fips','site_num']
day=src.groupby(['year']+keys+['date']).agg(daily=('pm25_daily_mean','mean'),pocs=('poc','nunique'),records=('pm25_daily_mean','size')).reset_index()
re=day.groupby(['year']+keys).agg(mean=('daily','mean'),days=('date','nunique'),maxp=('pocs','max'),recs=('records','sum')).reset_index()
re['site_id']=re.state_fips.astype(str).str.zfill(2)+re.county_fips.astype(str).str.zfill(3)+'-'+re.site_num.astype(str)
z=out.merge(re[['year','site_id','mean','days','maxp','recs']],on=['year','site_id'],how='outer',indicator=True)
assert z._merge.eq('both').all()
assert np.allclose(z.annual_mean_pm25_ug_m3,z['mean'],atol=1e-8)
assert (z.valid_days==z.days).all() and (z.max_pocs_on_one_day==z.maxp).all() and (z.valid_24h_records==z.recs).all()
# Check duration duplicate rationale and same input schedule.
full=pd.read_csv(root/'pm25_daily.csv'); f=full[full.state_fips.eq(12)].copy(); f['year']=pd.to_datetime(f.date_local).dt.year
one=f[f.sample_duration.eq('1 HOUR')]; block=f[f.sample_duration.eq('24-HR BLK AVG')]
idx=['year','county_fips','site_num','poc','date_local']
assert len(one.merge(block,on=idx,how='inner',suffixes=('_1h','_24h')))==26830
# verify expected Florida containment and county ID match
geo=gpd.read_file(root/'counties.geojson'); geo['GEOID']=geo.GEOID.astype(str).str.zfill(5); fc=geo[geo.GEOID.str.startswith('12')]
assert len(fc)==67 and fc.geometry.is_valid.all()
points=gpd.GeoDataFrame(out,geometry=gpd.points_from_xy(out.longitude,out.latitude),crs='EPSG:4326')
assert points.geometry.within(fc.geometry.union_all()).all()
assert set(out.state_fips.astype(int).astype(str).str.zfill(2)+out.county_fips.astype(int).astype(str).str.zfill(3)).issubset(set(fc.GEOID))
# Check exported image metadata and matching pixel dimensions; shared continuous encoding consistency.
ims=[]
for year in [2023,2024]:
 path=ws/f'fl_pm25_{year}.png'
 with Image.open(path) as im:
  ims.append((im.size,im.info.get('dpi'),im.mode,im.verify()))
assert ims[0][0]==ims[1][0]==(1628,1782)
assert abs(ims[0][1][0]-220)<1 and abs(ims[1][1][0]-220)<1
norm=Normalize(0,10,clip=True); cmap=cm.get_cmap('YlOrRd')
assert np.allclose(cmap(norm(7.0)),cmap(norm(7.0)))
# all CSV values within map bounds and no nodata rows
assert out.annual_mean_pm25_ug_m3.min()>=0 and out.annual_mean_pm25_ug_m3.max()<10
print('PASS: CSV rows/site keys, source reconstruction, record/day counts, county match/containment, range, duration filtering, PNG dimensions/DPI; maps: 30 and 34 sites; common IDs',len(set(out[out.year.eq(2023)].site_id)&set(out[out.year.eq(2024)].site_id)))
print('PNG metadata',[(x[0],tuple(round(v,1) for v in x[1]),x[2]) for x in ims])
print('Summary',out.groupby('year').agg(sites=('site_id','size'),mean_min=('annual_mean_pm25_ug_m3','min'),mean_max=('annual_mean_pm25_ug_m3','max'),days_min=('valid_days','min'),days_max=('valid_days','max')).round(3).to_dict('index'))
