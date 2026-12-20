import geopandas as gpd, pathlib, os
tr=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'").to_crs(26912)
j=gpd.sjoin(tr[['GEOID','geometry']],tr[['GEOID','geometry']],how='inner',predicate='intersects',lsuffix='a',rsuffix='b')
pairs=j[j.index < j.index_b]
vals=[]
for idx,row in pairs.iterrows():
 inter=tr.loc[idx].geometry.intersection(tr.loc[row.index_b].geometry)
 vals.append((tr.loc[idx,'GEOID'],tr.loc[row.index_b,'GEOID'],inter.area,inter.length))
print('pairs',len(pairs),'area overlaps',[(a,b,round(area,3)) for a,b,area,l in vals if area>0.01], 'sum',sum(x[2] for x in vals))
print('boundary length',sum(x[3] for x in vals))