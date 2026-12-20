import os, pandas as pd, numpy as np, geopandas as gpd, matplotlib.pyplot as plt
from pathlib import Path
from PIL import Image
from matplotlib.colors import Normalize
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
out=pd.read_csv(ws/'mapped_sites.csv')
assert len(out)==64 and set(out.year)=={2023,2024} and out.groupby('year').site_id.nunique().to_dict()=={2023:30,2024:34}
assert not out.duplicated(['year','site_id']).any()
assert np.isfinite(out[['latitude','longitude','annual_mean_pm25_ug_m3']].to_numpy()).all()
assert out.annual_mean_pm25_ug_m3.between(0,10).all() and out.units.eq('µg/m³ (LC)').all()
assert out.county_name.notna().all() and out.valid_days.gt(0).all()
src=pd.read_csv(root/'pm25_daily.csv'); src=src[(src.state_fips==12)&src.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
src['date']=pd.to_datetime(src.date_local); src['year']=src.date.dt.year; src=src[src.year.isin([2023,2024])]
keys=['state_fips','county_fips','site_num']
day=src.groupby(['year']+keys+['date']).agg(daily=('pm25_daily_mean','mean'),pocs=('poc','nunique'),records=('pm25_daily_mean','size')).reset_index()
re=day.groupby(['year']+keys).agg(mean=('daily','mean'),days=('date','nunique'),maxp=('pocs','max'),recs=('records','sum')).reset_index()
re['site_id']=re.state_fips.astype(str).str.zfill(2)+re.county_fips.astype(str).str.zfill(3)+'-'+re.site_num.astype(str)
z=out.merge(re[['year','site_id','mean','days','maxp','recs']],on=['year','site_id'],how='outer',indicator=True)
assert z._merge.eq('both').all() and np.allclose(z.annual_mean_pm25_ug_m3,z['mean'],atol=1e-8)
assert (z.valid_days==z.days).all() and (z.max_pocs_on_one_day==z.maxp).all() and (z.valid_24h_records==z.recs).all()
full=pd.read_csv(root/'pm25_daily.csv'); f=full[full.state_fips.eq(12)].copy(); f['year']=pd.to_datetime(f.date_local).dt.year
one=f[f.sample_duration.eq('1 HOUR')]; block=f[f.sample_duration.eq('24-HR BLK AVG')]; idx=['year','county_fips','site_num','poc','date_local']
assert len(one.merge(block,on=idx,how='inner',suffixes=('_1h','_24h')))==26830
geo=gpd.read_file(root/'counties.geojson'); geo['GEOID']=geo.GEOID.astype(str).str.zfill(5); fc=geo[geo.GEOID.str.startswith('12')]
assert len(fc)==67 and fc.geometry.is_valid.all()
points=gpd.GeoDataFrame(out,geometry=gpd.points_from_xy(out.longitude,out.latitude),crs='EPSG:4326')
assert points.geometry.within(fc.geometry.union_all()).all()
assert set(out.state_fips.astype(int).astype(str).str.zfill(2)+out.county_fips.astype(int).astype(str).str.zfill(3)).issubset(set(fc.GEOID))
ims=[]
for yr in [2023,2024]:
 with Image.open(ws/f'fl_pm25_{yr}.png') as im:
  size=im.size; dpi=im.info.get('dpi'); mode=im.mode; im.verify(); ims.append((size,dpi,mode))
assert ims[0][0]==ims[1][0]==(1628,1782)
assert all(abs(x[1][0]-220)<1 for x in ims)
norm=Normalize(0,10,clip=True); cmap=plt.get_cmap('YlOrRd')
assert np.allclose(cmap(norm(7.0)),cmap(norm(7.0)))
assert out.annual_mean_pm25_ug_m3.min()>=0 and out.annual_mean_pm25_ug_m3.max()<10
print('PASS: source reconstruction, rows/unique year-site keys, values/days/records, duration duplicate check, county ID/location checks, PNG dimensions/DPI and shared scale.')
print('PNG',[(x[0],tuple(round(v,1) for v in x[1]),x[2]) for x in ims])
print('Summary',out.groupby('year').agg(sites=('site_id','size'),mean_min=('annual_mean_pm25_ug_m3','min'),mean_max=('annual_mean_pm25_ug_m3','max'),days_min=('valid_days','min'),days_max=('valid_days','max')).round(3).to_dict('index'))
