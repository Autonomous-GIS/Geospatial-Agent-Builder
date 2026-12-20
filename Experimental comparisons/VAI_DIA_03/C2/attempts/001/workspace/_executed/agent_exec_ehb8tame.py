import geopandas as gpd, pathlib, os, numpy as np
from shapely.ops import unary_union
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg')
co=c[c.GEOID=='12086'].to_crs('EPSG:5070').geometry.iloc[0]
d=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].to_crs('EPSG:5070').copy()
d['geom_area']=d.area; d['in_area']=[g.intersection(co).area for g in d.geometry];d['out_area']=d.geom_area-d.in_area; d['infrac']=d.in_area/d.geom_area
for label, q in [('all',d),('exclude9900',d[d.TRACTCE!='990000']),('land positive',d[d.ALAND>0]),('special98',d[d.TRACTCE.str.startswith('98')]),('zeroALAND',d[d.ALAND==0])]:
 u=unary_union(list(q.geometry)); print(label,'n',len(q),'union km2',u.area/1e6,'outside',u.difference(co).area/1e6,'inside',u.intersection(co).area/1e6,'area outside %',u.difference(co).area/u.area*100)
print('zero ALAND records',d[d.ALAND==0][['GEOID','TRACTCE','NAMELSAD','ALAND','AWATER','geom_area','in_area','out_area']].assign(geom_area=lambda x:x.geom_area/1e6,in_area=lambda x:x.in_area/1e6,out_area=lambda x:x.out_area/1e6).to_string(index=False))
print('overlap sum-union',d.geom_area.sum()/1e6-unary_union(list(d.geometry)).area/1e6)
print('n frac<.999',sum(d.infrac<.999),'n fully outside',sum(d.in_area<1),'n partially',sum((d.in_area>1)&(d.out_area>1)))
print('county outside uninhabited? intersection by land fraction counts')
print(d.sort_values('out_area',ascending=False)[['GEOID','TRACTCE','ALAND','AWATER','infrac','geom_area','in_area','out_area']].head(12).to_string(index=False))