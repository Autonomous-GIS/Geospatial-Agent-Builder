import geopandas as gpd, shapely, pandas as pd, numpy as np, os, fiona
from shapely.geometry import shape
base=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(base+'/roads_wa.gpkg')
with fiona.open(base+'/counties.geojson') as s:
 king=next(shape(f['geometry']) for f in s if f['properties']['GEOID']=='53033')
print('king boundary bounds',king.bounds, 'valid',king.is_valid)
kg=roads[roads.county_geoid=='53033'].copy()
print('records',len(kg),'ids unique',kg.LINEARID.nunique(),'duplicate id rows',kg.LINEARID.duplicated(keep=False).sum(),'blank names',kg.FULLNAME.isna().sum())
print('geom validity',kg.geometry.is_valid.value_counts().to_dict(),'empty',kg.geometry.is_empty.sum())
# reproject
kgm=kg.to_crs(32610); bnd=gpd.GeoSeries([king],crs=4326).to_crs(32610).iloc[0]
print('bbox m',bnd.bounds)
# lengths
kgm['len_m']=kgm.length
print(kgm.len_m.describe(percentiles=[.5,.9,.95,.99]).to_dict())
print('zero lengths', (kgm.len_m==0).sum())
# exact geometry duplicate via WKB and same LINEARID
wkb=kg.geometry.to_wkb(hex=True)
print('exact duplicate geom rows',wkb.duplicated(keep=False).sum(),'exact duplicated groups',wkb.value_counts().gt(1).sum())
print('full attribute duplicates',kg.drop(columns='geometry').duplicated(keep=False).sum())
print('LINEARID freq >1',kg.LINEARID.value_counts().value_counts().sort_index().to_dict())
print('repeated id geom repeated exact groups',kg.assign(wkb=wkb).groupby('LINEARID').agg(n=('LINEARID','size'), geoms=('wkb','nunique')).query('n>1').head(10).to_string())