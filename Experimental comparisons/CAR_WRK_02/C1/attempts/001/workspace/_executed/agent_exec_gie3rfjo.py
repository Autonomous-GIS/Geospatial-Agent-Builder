from pathlib import Path
import os, pandas as pd, geopandas as gpd
from PIL import Image
out=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
# Verify POC count calculations against source, not just output row count.
r=pd.read_csv(root/'pm25_daily.csv',usecols=['state_fips','county_fips','site_num','poc','date_local'])
r=r[(r.state_fips==12)&(r.date_local.str[:4].isin(['2023','2024']))].copy();r['year']=r.date_local.str[:4].astype(int);r['county_fips']=r.county_fips.astype(int).astype(str).str.zfill(3)
exp=r.groupby(['year','county_fips','site_num']).poc.nunique().rename('poc_expected').reset_index()
a=pd.read_csv(out/'mapped_sites.csv')
chk=a.merge(exp,on=['year','county_fips','site_num'],validate='one_to_one')
assert (chk.poc_count==chk.poc_expected).all()
assert len(a)==64 and a.groupby('year').site_id.nunique().to_dict()=={2023:30,2024:34}
assert a.annual_mean_pm25_ug_m3.between(5,10).all()
assert a[['latitude','longitude','annual_mean_pm25_ug_m3']].notna().all().all()
for yr in [2023,2024]:
 im=Image.open(out/f'fl_pm25_{yr}.png'); assert im.format=='PNG'; print(yr,im.size,im.info.get('dpi'),len(a[a.year==yr]))
print('county count',len(gpd.read_file(root/'counties.geojson').query("STATEFP == '12'")))
print('checks passed', a.groupby('year').annual_mean_pm25_ug_m3.agg(['min','max','mean']).round(3).to_dict())