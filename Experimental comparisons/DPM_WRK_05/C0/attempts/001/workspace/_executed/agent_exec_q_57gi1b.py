import os
f=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(f).read()
s=s.replace('clipped = clipped[~clipped.geometry.is_empty & (clipped.geometry.length > 0)].copy()','clipped = clipped[~clipped.geometry.is_empty].copy()')
s=s.replace('clipped_m = clipped.to_crs(METRIC_CRS)\nclipped["segment_miles"] = clipped_m.geometry.length.to_numpy() / M_PER_MILE','clipped_m = clipped.to_crs(METRIC_CRS)\npositive = clipped_m.geometry.length > 0\nclipped = clipped.loc[positive].copy()\nclipped_m = clipped_m.loc[positive]\nclipped["segment_miles"] = clipped_m.geometry.length.to_numpy() / M_PER_MILE')
open(f,'w').write(s)
