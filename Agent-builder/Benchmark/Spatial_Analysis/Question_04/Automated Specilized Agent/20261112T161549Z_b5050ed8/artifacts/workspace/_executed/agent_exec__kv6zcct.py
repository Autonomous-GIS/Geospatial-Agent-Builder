import os, geopandas as gpd, pandas as pd
base=os.environ['AGENT_DATA_DIR']
n=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg')); a=gpd.read_file(os.path.join(base,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(base,'school_summary_b.gpkg'))
# point relationships
assign=[]
for _,r in s.iterrows():
 hits=n.loc[n.geometry.apply(lambda p: p.covers(r.geometry)), 'nta2020'].tolist()
 strict=n.loc[n.geometry.apply(lambda p: p.contains(r.geometry)), 'nta2020'].tolist()
 assign.append((r.ATS, hits, strict))
from collections import Counter
print('covers hit count dist',Counter(len(x[1]) for x in assign),'strict hit count dist',Counter(len(x[2]) for x in assign))
print('outside',sum(len(x[1])==0 for x in assign),'multi',sum(len(x[1])>1 for x in assign),'boundary-related (covers vs contains differs)',sum(len(x[1])!=len(x[2]) for x in assign))
print('examples',[(ats,h,st) for ats,h,st in assign if len(h)!=1 or len(st)!=1][:30])
