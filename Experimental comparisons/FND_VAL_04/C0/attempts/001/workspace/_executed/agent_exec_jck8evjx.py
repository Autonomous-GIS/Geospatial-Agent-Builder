# execute spatial overlay and summarize by tract
import shapely, numpy as np, pandas as pd, time
valid_idx=np.flatnonzero(king.len_clip_m.to_numpy()>0)
rgeom=king.geom_clip.to_numpy()[valid_idx]
tgeom=kt.geometry.to_numpy()
tree=shapely.STRtree(tgeom)
pairs=tree.query(rgeom,predicate='intersects') # (roads subset idx, tracts idx)
print('candidate pairs',pairs.shape[1], 'roads with tract cand',len(np.unique(pairs[0])))
inter=shapely.intersection(rgeom[pairs[0]],tgeom[pairs[1]])
ilen=shapely.length(inter)
raw_by=np.bincount(pairs[1],weights=ilen,minlength=len(kt))
# line-by-line raw sum and clipped line length stats
rawline=np.bincount(pairs[0],weights=ilen,minlength=len(rgeom))
line_direct=shapely.length(rgeom)
delta=rawline-line_direct
print('overlay raw km',raw_by.sum()/1000,'direct km',line_direct.sum()/1000,'excess km',delta.sum()/1000)
print('lines raw>direct 1cm',np.sum(delta>0.01),'raw<direct -1cm',np.sum(delta<-.01),'max excess m',delta.max(),'max gap m',delta.min())
print('tract with zero overlays',np.sum(raw_by==0))
print('county tract totals etc',len(kt),kt.GEOID.iloc[0],kt.GEOID.iloc[-1])