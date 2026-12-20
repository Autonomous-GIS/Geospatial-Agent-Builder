import geopandas as gpd, pathlib, os, numpy as np, pandas as pd
from shapely.ops import unary_union
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); r=r[r.county_geoid=='42027'].copy().reset_index(drop=True).to_crs(crs); r['road_idx']=np.arange(len(r)); r['L']=r.length
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='42027'].to_crs(crs).geometry.iloc[0]
t=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); t=t[t.GEOID.str.startswith('42027')][['GEOID','geometry']].to_crs(crs)
# portions in county and portions in county + union of tract polygons
county_geom=r.geometry.map(lambda g:g.intersection(c))
county_l=county_geom.map(lambda g:g.length)
tract_union=unary_union(list(t.geometry))
ct_geom=r.geometry.map(lambda g:g.intersection(c).intersection(tract_union))
ct_l=ct_geom.map(lambda g:g.length)
print('sum input',r.L.sum()/1000,'county clip',county_l.sum()/1000,'county outside', (r.L.sum()-county_l.sum())/1000,'county+tract union',ct_l.sum()/1000,'within county no tract', (county_l.sum()-ct_l.sum())/1000)
# transform segmented geometry into lines-only gdf for overlay
cc=gpd.GeoDataFrame({'road_idx':r.road_idx,'geometry':county_geom},crs=crs)
# explode geometry collection into line components, overlay may take collections; select lineal via shapely.get_parts/collection
cc['geometry']=cc.geometry.map(lambda g: g if g.geom_type in ['LineString','MultiLineString'] else unary_union([x for x in getattr(g,'geoms',[]) if x.geom_type in ['LineString','MultiLineString']]))
cc=cc[~cc.geometry.is_empty & (cc.geometry.length>0)]
co=gpd.overlay(cc,t,how='intersection',keep_geom_type=True); co['seglen']=co.length
print('county clipped line intersections by tracts raw sum',co.seglen.sum()/1000,'pairs',len(co),'features',co.road_idx.nunique())
# unique assigning boundary duplicate in GEOID order
uniq=0
for rid,group in co.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
    prior=None
    for _,row in group.iterrows():
        geo=row.geometry if prior is None else row.geometry.difference(prior)
        uniq += geo.length
        prior= row.geometry if prior is None else unary_union([prior,row.geometry])
print('county+tract unique overlay',uniq/1000,'unassigned county length', (county_l.sum()-uniq)/1000)
