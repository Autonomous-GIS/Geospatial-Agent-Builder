import os,pandas as pd,geopandas as gpd,numpy as np,rasterio
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv')); x=df[(df.state_fips==53)&(df.county_fips==33)&df.date_local.str.startswith('2024')&df.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy()
x['value']=pd.to_numeric(x.pm25_daily_mean,errors='coerce'); print('valid',x.value.notna().sum(),'rows',len(x),'neg',int((x.value<0).sum()))
day=x.groupby(['site_num','date_local']).agg(n=('value','count'),daily=('value','mean')).reset_index(); print(day.groupby('site_num').agg(days=('date_local','nunique'), avg=('daily','mean'), min=('daily','min'),max=('daily','max')).to_string()); print('dupe daily',day.n.gt(1).sum(),'max dup',day.n.max())
g=gpd.read_file(os.path.join(D,'counties.geojson')); king=g[g.GEOID=='53033'].to_crs(5070); roi=king.geometry.iloc[0].buffer(25000)
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 from rasterio.windows import from_bounds
 b=roi.bounds; win=from_bounds(*b,transform=r.transform).round_offsets().round_lengths(); print('roi bounds',b,'window',win,'shape',int(win.height),int(win.width)); print('raster nodata',r.nodata,'window bounds',r.window_bounds(win))