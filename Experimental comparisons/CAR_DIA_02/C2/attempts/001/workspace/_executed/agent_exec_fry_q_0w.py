import geopandas as gpd, pandas as pd, numpy as np, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'").to_crs(26912)
print('tract validity',tr.geometry.is_valid.all(), 'empty',tr.geometry.is_empty.sum())
# all intersecting pairs and positive overlap area
j=gpd.sjoin(tr[['GEOID','geometry']],tr[['GEOID','geometry']],how='inner',predicate='intersects',lsuffix='a',rsuffix='b')
pairs=j[j.index<j.index_right]
print('pair intersections',len(pairs))
vals=[]
for idx,row in pairs.iterrows():
 a=tr.loc[idx].geometry; b=tr.loc[row.index_right].geometry
 inter=a.intersection(b)
 vals.append((tr.loc[idx,'GEOID'],tr.loc[row.index_right,'GEOID'],inter.area, inter.length))
print('area overlaps',[(a,b,round(area,2)) for a,b,area,l in vals if area>0.01][:20], 'sumarea',sum(x[2] for x in vals))
