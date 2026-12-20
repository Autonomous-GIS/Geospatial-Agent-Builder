import geopandas as gpd, fiona, os, numpy as np, pandas as pd
from shapely.geometry import shape
roads=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg');
with fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') as s: boundary=shape(next(f['geometry'] for f in s if f['properties']['GEOID']=='53033'))
rm=roads.to_crs(32610); b=gpd.GeoSeries([boundary],crs=4326).to_crs(32610).iloc[0]
idx=rm.sindex.query(b,predicate='intersects'); c=rm.iloc[idx].copy()
cl=[g.intersection(b) for g in c.geometry]; c['cl']=cl;c['clm']=[g.length for g in cl]
print('bbox intersect rows',len(c),'nonzero >1mm',sum(c.clm>0.001),'point touches',sum(c.clm<=.001),'sum km',sum(c.clm)/1000,'record attributed counts',c.groupby('county_geoid').size().to_dict())
# clipped duplicates canonical geometry
nonzero=c[c.clm>.001].copy(); # geometry in projected
nw=nonzero.cl.map(lambda g:g.normalize().wkb); vc=nw.value_counts(); print('clipped normalized duplicate rows/groups',int(vc[vc>1].sum()),len(vc[vc>1]),'size histogram',vc[vc>1].value_counts().to_dict())
print('dup additional length km',nonzero.assign(key=nw).groupby('key').agg(n=('clm','size'),l=('clm','first')).query('n>1').eval('(n-1)*l').sum()/1000)
# Geoid-based raw lengths & clipped full vs source geoid only
print('length source geoid target raw',rm[rm.county_geoid=='53033'].length.sum()/1000)
print('clipped king-code km',nonzero[nonzero.county_geoid=='53033'].clm.sum()/1000)
print('by attribution clipped length',nonzero.groupby('county_geoid').clm.sum().div(1000).sort_values(ascending=False).head(10).to_dict())
# compare geometry duplicate target exact within target source
