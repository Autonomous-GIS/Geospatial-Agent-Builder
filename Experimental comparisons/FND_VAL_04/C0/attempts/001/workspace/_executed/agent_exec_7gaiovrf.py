import geopandas as gpd, pandas as pd, numpy as np, json, os, shapely, time
from shapely.geometry import shape
p=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(p,'roads_wa.gpkg')); tracts=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'))
f=next(x for x in json.load(open(os.path.join(p,'counties.geojson')))['features'] if x['properties']['GEOID']=='53033')
county=gpd.GeoSeries([shape(f['geometry'])],crs=4326).to_crs(32610).iloc[0]
r=roads[roads.county_geoid.eq('53033')].copy().to_crs(32610).reset_index(drop=True); t=tracts[tracts.GEOID.str.startswith('53033')].copy().to_crs(32610).sort_values('GEOID').reset_index(drop=True)
r['clip']=shapely.intersection(r.geometry.array,county); r['direct']=shapely.length(r['clip'].array)
valid_idx=np.flatnonzero(r.direct.to_numpy()>0); rg=r['clip'].to_numpy()[valid_idx]; tg=t.geometry.to_numpy()
tree=shapely.STRtree(tg); pairs=tree.query(rg,predicate='intersects')
print('candidate pairs',pairs.shape[1], 'roads with tract cand',len(np.unique(pairs[0])))
inter=shapely.intersection(rg[pairs[0]],tg[pairs[1]]); ilen=shapely.length(inter)
raw_by=np.bincount(pairs[1],weights=ilen,minlength=len(t)); rawline=np.bincount(pairs[0],weights=ilen,minlength=len(rg)); line_direct=shapely.length(rg); delta=rawline-line_direct
print('raw km',raw_by.sum()/1000,'direct km',line_direct.sum()/1000,'excess km',delta.sum()/1000)
print('lines raw>direct 1cm',np.sum(delta>.01),'raw<direct -1cm',np.sum(delta<-.01),'max excess',delta.max(),'min',delta.min())
print('zero overlay tracts',np.sum(raw_by==0), 'tract n',len(t))