import geopandas as gpd, pandas as pd, numpy as np, os, pathlib, collections
from shapely.geometry import LineString
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
roads=gpd.read_file(root/'roads_wa.gpkg',layer='roads')
c=gpd.read_file(root/'counties.geojson'); king=c.loc[c.GEOID.astype(str)=='53033'].to_crs('EPSG:4326')
r=roads[roads.county_geoid.astype(str)=='53033'].copy().reset_index(drop=True)
print('king county_geoid count',len(r),'bounds',r.total_bounds)
print('null',r.isna().sum().to_dict())
for col in r.columns.drop('geometry'):
 print(col,'nunique',r[col].nunique(dropna=True),'top',r[col].value_counts(dropna=False).head(20).to_dict())
print('linearid duplicated rows',int(r.LINEARID.duplicated(keep=False).sum()), 'duplicate keys',int(r.LINEARID.duplicated().sum()))
print('exact geom duplicated',int(r.geometry.map(lambda x:x.wkb).duplicated(keep=False).sum()))
print('geom validity',r.geometry.is_valid.sum(), 'empty',r.geometry.is_empty.sum(),'lengthzero',sum(r.to_crs(32610).geometry.length==0))
# intersects, within, outside computed projected polygon; clip lengths
rp=r.to_crs(32610); kp=king.to_crs(32610).geometry.iloc[0]
out=[]
for idx,g in enumerate(rp.geometry):
 L=g.length; inside=g.intersection(kp).length
 out.append((L,inside))
a=np.array(out)
print('spatial assigned rows',len(r),'no intersection',int((a[:,1]==0).sum()),'not fully inside',int((a[:,1]+1e-6<a[:,0]).sum()), 'outside len m',round(float((a[:,0]-a[:,1]).sum()),1),'all len km',round(float(a[:,0].sum()/1000),1),'clipped km',round(float(a[:,1].sum()/1000),1))
print('geometry clipped rows',int((a[:,1]+1e-6<a[:,0]).sum()),'max outside km',round(float((a[:,0]-a[:,1]).max()/1000),3))
# per type and fields relationships
print('MTFCC/RTTYP')
print(pd.crosstab(r.MTFCC,r.RTTYP,dropna=False).to_string())
