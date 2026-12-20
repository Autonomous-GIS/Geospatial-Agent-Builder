import os,json,time
import numpy as np,pandas as pd,geopandas as gpd,shapely
from shapely.geometry import shape
from pyproj import Geod,Transformer
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']; t0=time.time()
roads=gpd.read_file(p+'/roads_wa.gpkg'); tracts=gpd.read_file(p+'/tracts_wa.gpkg')
f=next(x for x in json.load(open(p+'/counties.geojson'))['features'] if x['properties'].get('GEOID')=='53033'); c=gpd.GeoSeries([shape(f['geometry'])],crs=4326).to_crs(32610).iloc[0]
king=roads[roads.county_geoid.eq('53033')].copy().to_crs(32610).reset_index(drop=True); kt=tracts[tracts.GEOID.astype(str).str.startswith('53033')].copy().to_crs(32610).sort_values('GEOID').reset_index(drop=True)
clips=shapely.intersection(king.geometry.array,c); lengths=shapely.length(clips); positive=lengths>0
print('load/clip',time.time()-t0,flush=True)
unique=shapely.union_all(clips[positive]); unique_len=float(shapely.length(unique)); components=np.asarray(unique.geoms,dtype=object) if hasattr(unique,'geoms') else np.array([unique],dtype=object)
print('union',len(components),unique_len/1000,time.time()-t0,flush=True)
tgeom=kt.geometry.to_numpy(); tree=shapely.STRtree(tgeom)
# raw record lengths by tract, positive overlap intersections
srcpairs=tree.query(clips[positive],predicate='intersects'); srcinter=shapely.intersection(clips[positive][srcpairs[0]],tgeom[srcpairs[1]]); srcl=shapely.length(srcinter)
source_raw_by=np.bincount(srcpairs[1],weights=srcl,minlength=len(kt)); src_counts=np.bincount(srcpairs[1][srcl>0],minlength=len(kt))
print('source overlay',time.time()-t0, 'pairs',srcpairs.shape[1], flush=True)
# union line component overlay
pairs=tree.query(components,predicate='intersects'); ix=shapely.intersection(components[pairs[0]],tgeom[pairs[1]]); lens=shapely.length(ix)
raw_by=np.bincount(pairs[1],weights=lens,minlength=len(kt)); rawsum=float(lens.sum())
line_len=shapely.length(components); line_raw=np.bincount(pairs[0],weights=lens,minlength=len(components)); diff=line_raw-line_len
print('union overlay',time.time()-t0,'pairs',pairs.shape[1],'components over',np.sum(diff>1e-5),'under',np.sum(diff < -1e-5),'rawkm',rawsum/1000,flush=True)
# Correct only components with duplicate boundary overlap or uncovered gaps. For ordinary components retain intersections.
alloc_by=raw_by.copy(); overids=np.flatnonzero(diff>1e-5); underids=np.flatnonzero(diff < -1e-5)
# component index => pair positions, sorted by tract index
order=np.lexsort((pairs[1],pairs[0])); pc=pairs[0][order]; pt=pairs[1][order]; gg=ix[order]; ll=lens[order]
starts=np.r_[0,np.flatnonzero(np.diff(pc))+1]; ends=np.r_[starts[1:],len(pc)]; groups={int(pc[s]):(s,e) for s,e in zip(starts,ends)}
for ci in overids:
 s,e=groups[int(ci)]; # subtract duplicate pieces from later GEOIDs
 curr=[]; claimed=shapely.GeometryCollection(); newvals=[]
 for pos in range(s,e):
  part=shapely.difference(gg[pos],claimed); newvals.append(float(shapely.length(part))); claimed=shapely.union(claimed,gg[pos])
 # updates existing tract values by difference raw contribution - allocated part
 for pos,newv in zip(range(s,e),newvals): alloc_by[pt[pos]]-=ll[pos]-newv
for ci in underids:
 s,e=groups[int(ci)]; rem=shapely.difference(components[ci],shapely.union_all(gg[s:e])); remm=float(shapely.length(rem))
 if remm>1e-5:
  near=int(np.argmin(shapely.distance(tgeom,rem))); alloc_by[near]+=remm
alloc_sum=float(alloc_by.sum())
print('allocation',time.time()-t0,'overaffected',len(overids),'under',len(underids),'rawkm',rawsum/1000,'alloc km',alloc_sum/1000,'unique',unique_len/1000,flush=True)
# Independent geodesic length of unique lines, transformed back from UTM
transformer=Transformer.from_crs(32610,4326,always_xy=True); unique_ll=shapely.transform(unique,transformer.transform); geod=Geod(ellps='WGS84'); geod_unique=float(geod.geometry_length(unique_ll))
# direct raw feature lengths geodesic
clip_ll=shapely.transform(clips[positive],transformer.transform); feature_geod=float(sum(geod.geometry_length(g) for g in clip_ll))
print('geod',geod_unique/1000,feature_geod/1000,'done',time.time()-t0,flush=True)
print('totals raw feat tract',source_raw_by.sum()/1000,'source feature clipped',lengths.sum()/1000,'unclipped',shapely.length(king.geometry.array).sum()/1000)
