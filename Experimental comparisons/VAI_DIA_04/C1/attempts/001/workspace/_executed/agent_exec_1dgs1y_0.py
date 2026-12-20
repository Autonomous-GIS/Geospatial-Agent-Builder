import geopandas as gpd, os, numpy as np, pandas as pd
base=os.environ['AGENT_DATA_DIR']; p=os.path.join(base,'roads_pa.gpkg')
r=gpd.read_file(p,where="county_geoid = '42027'").to_crs('EPSG:32618')
b=gpd.read_file(os.path.join(base,'counties.geojson'),where="GEOID = '42027'").to_crs('EPSG:32618').geometry.iloc[0]
inter=r.geometry.intersects(b)
within=r.geometry.within(b)
clip=r.geometry.intersection(b)
orig=r.length; inside=clip.length
out=orig-inside
print('intersects',int(inter.sum()),'fully within',int(within.sum()),'not intersect',int((~inter).sum()),'partial length >1m',int((out>1).sum()),'all out km',out.sum()/1000,'out-only km',orig[~inter].sum()/1000,'partial out km',out[inter].sum()/1000)
print('top outliers',pd.DataFrame({'fullname':r.FULLNAME,'mtfcc':r.MTFCC,'length':orig,'outside':out}).sort_values('outside',ascending=False).head(8).to_string(index=False))
print('center road length by mtfcc')
df=pd.DataFrame({'m':r.MTFCC,'n':1,'km':orig/1000})
print(df.groupby('m').agg(n=('n','sum'),km=('km','sum')).sort_values('km',ascending=False).round(3).to_string())