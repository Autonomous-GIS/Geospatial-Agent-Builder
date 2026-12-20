import os, json, math, time
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import shape
from pyproj import Geod
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(os.path.join(p,'roads_wa.gpkg'))
tracts=gpd.read_file(os.path.join(p,'tracts_wa.gpkg'))
county_feat=next(f for f in json.load(open(os.path.join(p,'counties.geojson')))['features'] if f['properties'].get('GEOID')=='53033')
county_ll=shape(county_feat['geometry'])
crs='EPSG:32610'
county=gpd.GeoSeries([county_ll],crs='EPSG:4326').to_crs(crs).iloc[0]
king=roads.loc[roads.county_geoid.eq('53033')].copy().to_crs(crs).reset_index(drop=True)
kt=tracts.loc[tracts.GEOID.astype(str).str.startswith('53033')].copy().to_crs(crs).sort_values('GEOID').reset_index(drop=True)
# County clip each county-attributed source record
road_clips=shapely.intersection(king.geometry.array,county)
road_lengths=shapely.length(road_clips)
positive=road_lengths>0
# Unique planar linework: dissolve exact/partial coincidence after county clipping
unique=shapely.union_all(road_clips[positive])
unique_len=float(shapely.length(unique))
source_clipped_km=float(road_lengths.sum()/1000)
source_unclipped_km=float(shapely.length(king.geometry.array).sum()/1000)
# Overlapping tract overlays for record-based estimate (independent of direct county total)
tgeom=kt.geometry.to_numpy(); tree=shapely.STRtree(tgeom)
source_geom=road_clips[positive]
pairs=tree.query(source_geom,predicate='intersects')
source_inter=shapely.intersection(source_geom[pairs[0]],tgeom[pairs[1]])
source_inter_len=shapely.length(source_inter)
source_by_tract=np.bincount(pairs[1],weights=source_inter_len,minlength=len(kt))
source_count_by_tract=np.bincount(pairs[1][source_inter_len>0],minlength=len(kt))
source_tract_sum=float(source_by_tract.sum())
# Unique union linework tract intersections; raw result can count a boundary line in both neighboring tracts
upairs=tree.query(np.array([unique],dtype=object),predicate='intersects')
# tree query returns one linework geometry index 0 paired to tract index
uinter=shapely.intersection(unique,tgeom[upairs[1]])
uinter_len=shapely.length(uinter)
unique_raw_by=np.zeros(len(kt)); unique_raw_by[upairs[1]]=uinter_len
unique_raw_sum=float(uinter_len.sum())
# Allocate tract-boundary coincidence once, by smallest GEOID; residual outside tract coverage to nearest tract
allocated=np.zeros(len(kt)); claimed=shapely.GeometryCollection()
# sort intersections by GEOID because kt already sorted; includes only intersecting tract indexes
for idx, geom in sorted(zip(upairs[1].tolist(),uinter.tolist()),key=lambda x:x[0]):
    part=shapely.difference(geom,claimed)
    plen=float(shapely.length(part))
    if plen>0: allocated[idx]+=plen
    claimed=shapely.union(claimed,geom)
remainder=shapely.difference(unique,claimed)
remainder_len=float(shapely.length(remainder))
if remainder_len>1e-7:
    # Residuals should be tiny due to source-boundary vintage/precision. Allocate each connected part to nearest tract.
    parts=list(remainder.geoms) if hasattr(remainder,'geoms') else [remainder]
    for part in parts:
        if shapely.length(part)<=1e-7: continue
        d=shapely.distance(tgeom,part)
        nearest=int(np.argmin(d)); allocated[nearest]+=float(shapely.length(part))
allocated_sum=float(allocated.sum())
# independent ellipsoidal geodesic length of unique linework after inverse reprojection
unique_ll=shapely.transform(unique, lambda x,y,z=None: __import__('pyproj').Transformer.from_crs(crs,'EPSG:4326',always_xy=True).transform(x,y))
geod=Geod(ellps='WGS84'); unique_geod_m=float(geod.geometry_length(unique_ll))
# geodesic length of feature records for comparison
trans=__import__('pyproj').Transformer.from_crs(crs,'EPSG:4326',always_xy=True)
clip_ll=shapely.transform(road_clips[positive],lambda x,y,z=None: trans.transform(x,y))
feature_geod_m=float(sum(geod.geometry_length(g) for g in clip_ll))
# all relevant totals
print('features',len(king),'positive',positive.sum(),'tracts',len(kt),'source_clipped_km',source_clipped_km)
print('unique_km',unique_len/1000,'unique_geod_km',unique_geod_m/1000,'feature_geod_km',feature_geod_m/1000)
print('source tract raw km',source_tract_sum/1000,'union raw tract km',unique_raw_sum/1000,'allocated km',allocated_sum/1000,'remainder km',remainder_len/1000)
print('sums by tract check',np.sum(allocated)/1000,'uncovered tract count',sum(unique_raw_by==0),'boundary duplicate adjustment km',(unique_raw_sum-allocated_sum)/1000)
