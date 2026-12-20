import os, pandas as pd, numpy as np, geopandas as gpd, rasterio
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR'];
df=pd.read_csv(base+'/conestoga_gauge_daily_2021.csv'); df['date']=pd.to_datetime(df.date); q='discharge_cfs';
print('period',df.date.min(),df.date.max(),'n',len(df),'date gaps',df.date.diff().value_counts().to_dict(),'dupe',df.date.duplicated().sum(),'quality',df['119618_00060_00003_cd'].value_counts().to_dict())
print('stats',df[q].describe(percentiles=[.5,.75,.9,.95,.99]).to_dict(),'total volume cf',df[q].sum()*86400,'mean cms',df[q].mean()*0.028316846592)
print('monthly',df.assign(month=df.date.dt.month).groupby('month')[q].agg(['count','mean','median','max']).to_string())
print('top 15',df.nlargest(15,q)[['date',q]].to_string(index=False))
# Events periods with > 1000 cfs and peaks
for thresh in [500,1000,2000]:
 x=df[q]>thresh; grp=x.ne(x.shift()).cumsum(); events=[]
 for _,g in df[x].groupby(grp[x]): events.append((g.date.min().date(),g.date.max().date(),len(g),g[q].max(),g.loc[g[q].idxmax(),'date'].date()))
 print('above',thresh,events)
# all days > upper quantiles and daily increases
print('date values')
print(df.loc[df[q]>=df[q].quantile(.9),['date',q]].to_string(index=False))
# GIS
poly=gpd.read_file(base+'/H02_regional.gpkg'); pt=gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(poly.crs).geometry.iloc[0]
print('poly crs bounds',poly.crs,poly.total_bounds,'fields',poly[['huc8','huc12','name','hutype','humod','tohuc','areasqkm','noncontributingareasqkm']].describe(include='all').to_string())
print('huc8',poly.huc8.value_counts().to_dict(),'hutype',poly.hutype.value_counts(dropna=False).to_dict(),'humod',poly.humod.value_counts(dropna=False).to_dict(),'unique names',poly.name.nunique())
contains=poly[poly.geometry.intersects(pt)]
print('point intersects units',contains[['huc8','huc12','name','hutype','humod','tohuc','areasqkm','noncontributingareasqkm']].to_string(index=False))
print('all units')
print(poly[['huc8','huc12','name','hutype','humod','tohuc','areasqkm','noncontributingareasqkm']].sort_values('huc12').to_string(index=False))
with rasterio.open(base+'/H01_lancaster_dem.tif') as r:
 print('dem',r.crs,r.bounds,r.res,r.width,r.height,r.nodata,r.dtypes,r.transform)
 print('outlet in dem extent?',r.bounds.left<=pt.x<=r.bounds.right and r.bounds.bottom<=pt.y<=r.bounds.top)
