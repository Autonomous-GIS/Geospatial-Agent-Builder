import geopandas as gpd,pandas as pd,numpy as np,os,shapely,itertools,json,math
from collections import defaultdict
b=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True)
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True); r['src_id']=np.arange(len(r))
assert len(t)==41 and t.GEOID.is_unique and len(r)>0 and not r.geometry.is_empty.any()
# Pair each road with every tract it intersects; intersections are computed in metres.
p=gpd.sjoin(r[['src_id','geometry']],t[['GEOID','geometry']],predicate='intersects')
left=r.geometry.to_numpy()[p.index.to_numpy()]; right=t.geometry.to_numpy()[p['index_right'].to_numpy()]
p=p.copy(); p['ovgeom']=shapely.intersection(left,right); p['raw_m']=shapely.length(p.ovgeom.to_numpy())
p=p[p.raw_m>1e-7].copy()
# For the clipped baseline, split line portions coincident with shared tract boundaries equally.
alloc=[]; shared_pair_lengths=[]; shared_feature_ids=set(); raw_overlap_m=float(p.raw_m.sum())
for fid,g in p.groupby('src_id',sort=False):
 g=g.sort_values('GEOID'); rec=list(g[['GEOID','ovgeom','raw_m']].itertuples(index=False,name=None)); shared_by=np.zeros(len(rec))
 for i in range(len(rec)):
  for j in range(i+1,len(rec)):
   s=float(rec[i][1].intersection(rec[j][1]).length)
   if s>1e-7:
    shared_by[i]+=s; shared_by[j]+=s; shared_pair_lengths.append(s); shared_feature_ids.add(int(fid))
 for i,(geoid,geom,raw) in enumerate(rec):
  if shared_by[i]>raw+1e-5: raise ValueError(f'Overlapping shared line overcount on road {fid}')
  alloc.append((int(fid),geoid,float(raw-shared_by[i]/2)))
a=pd.DataFrame(alloc,columns=['src_id','GEOID','alloc_m'])
# Baseline footprint length = line intersected with union of tracts; pair allocations must conserve it.
tract_union=t.geometry.union_all()
clipped=shapely.intersection(r.geometry.to_numpy(),tract_union)
clip_m=np.asarray(shapely.length(clipped),float)
clipped_total=float(clip_m.sum())
if abs(a.alloc_m.sum()-clipped_total)>1e-4: raise ValueError('Tract clip allocation does not conserve union length')
# Midpoint method: assign each feature's in-study-area length to tract at halfway along its clipped line length.
def midpt(g):
 if g.geom_type=='LineString': return g.interpolate(g.length/2)
 parts=[]
 def collect(x):
  if x.geom_type=='LineString': parts.append(x)
  elif hasattr(x,'geoms'):
   for z in x.geoms: collect(z)
 collect(g)
 total=sum(z.length for z in parts); target=total/2
 for z in parts:
  if target<=z.length: return z.interpolate(target)
  target-=z.length
 return parts[-1].interpolate(parts[-1].length/2)
mid_geoms=[midpt(g) if L>1e-7 else None for g,L in zip(clipped,clip_m)]
valid=[i for i,g in enumerate(mid_geoms) if g is not None]
pts=gpd.GeoDataFrame({'src_id':valid},geometry=[mid_geoms[i] for i in valid],crs=t.crs)
mp=gpd.sjoin(pts,t[['GEOID','geometry']],predicate='intersects').reset_index(names='pointrow')
mp=mp.sort_values(['src_id','GEOID']).drop_duplicates('src_id',keep='first')
mid_geoid=mp.set_index('src_id').GEOID.to_dict()
if len(mid_geoid)!=len(valid): raise ValueError(f'{len(valid)-len(mid_geoid)} clipped midpoints not assigned to a tract')
# Largest-overlap whole-feature assignment; deterministic smallest GEOID breaks exact ties.
max_rows=[]
for fid,g in a.groupby('src_id'):
 maxv=g.alloc_m.max(); tied=g[np.abs(g.alloc_m-maxv)<1e-7].sort_values('GEOID')
 max_rows.append((int(fid),tied.iloc[0].GEOID,float(clip_m[int(fid)])))
ma=pd.DataFrame(max_rows,columns=['src_id','GEOID','alloc_m'])
# Aggregates and per-tract feature counts.
clip_by=a.groupby('GEOID').alloc_m.sum()
mid_df=pd.DataFrame({'src_id':list(mid_geoid),'GEOID':list(mid_geoid.values()),'m':clip_m[list(mid_geoid)]})
mid_by=mid_df.groupby('GEOID').m.sum(); mid_count=mid_df.groupby('GEOID').src_id.nunique()
max_by=ma.groupby('GEOID').alloc_m.sum(); max_count=ma.groupby('GEOID').src_id.nunique()
clip_count=a.groupby('GEOID').src_id.nunique()
out=t[['GEOID','NAME','NAMELSAD']].copy()
out['clipped_length_km']=out.GEOID.map(clip_by).fillna(0)/1000
out['midpoint_assigned_length_km']=out.GEOID.map(mid_by).fillna(0)/1000
out['largest_overlap_assigned_length_km']=out.GEOID.map(max_by).fillna(0)/1000
out['midpoint_minus_clipped_km']=out.midpoint_assigned_length_km-out.clipped_length_km
out['midpoint_change_pct']=np.where(out.clipped_length_km!=0,100*out.midpoint_minus_clipped_km/out.clipped_length_km,np.nan)
out['largest_overlap_minus_clipped_km']=out.largest_overlap_assigned_length_km-out.clipped_length_km
out['largest_overlap_change_pct']=np.where(out.clipped_length_km!=0,100*out.largest_overlap_minus_clipped_km/out.clipped_length_km,np.nan)
out['clipped_feature_count']=out.GEOID.map(clip_count).fillna(0).astype(int)
out['midpoint_feature_count']=out.GEOID.map(mid_count).fillna(0).astype(int)
out['largest_overlap_feature_count']=out.GEOID.map(max_count).fillna(0).astype(int)
# Round only for deliverable; no rounding used for assignment/comparison.
for col in [c for c in out.columns if c.endswith('_km') or c.endswith('_pct')]: out[col]=out[col].round(3 if col.endswith('_km') else 2)
out.to_csv(os.path.join(ws,'tract_road_method_comparison.csv'),index=False)
# summaries
sums={col:float(out[col].sum()) for col in ['clipped_length_km','midpoint_assigned_length_km','largest_overlap_assigned_length_km']}
# Use unrounded computation for exact cross-checks.
print('tracts',len(t),'road features',len(r),'codes',r.MTFCC.value_counts(dropna=False).to_dict())
print('sums',sums,'unrounded clipped',clipped_total/1000,'mid',mid_df.m.sum()/1000,'max',ma.alloc_m.sum()/1000)
print('midpoint boundary ties',int((mp.groupby('src_id').size()>1).sum()),'midpoint geom types',pd.Series([g.geom_type for g in clipped]).value_counts().to_dict())
print('boundary shared km',sum(shared_pair_lengths)/1000,'features boundary-coincident',len(shared_feature_ids),'unique road features in tract',len(valid),'maximum assignments',len(ma),'ties max overlap',sum(1 for fid,g in a.groupby('src_id') if (g.alloc_m.max()-g.alloc_m).lt(1e-7).sum()>1))
print(out.head().to_string(index=False)); print('largest changes')
print(out.assign(absdiff=(out.midpoint_minus_clipped_km).abs()).sort_values('absdiff',ascending=False)[['GEOID','clipped_length_km','midpoint_assigned_length_km','midpoint_minus_clipped_km','midpoint_change_pct']].head(5).to_string(index=False))