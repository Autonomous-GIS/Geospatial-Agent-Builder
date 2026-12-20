import geopandas as gpd,os,shapely,numpy as np
base=os.environ['AGENT_DATA_DIR'];
tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts');tr=tr[tr.GEOID.str.startswith('04013')].copy().reset_index(drop=True).to_crs(26912)
r=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads');r=r[r.county_geoid.eq('04013')].copy();r['source_row_id']=r.index+1;r=r.to_crs(26912).set_index('source_row_id')
rid=265937
line=r.loc[rid].geometry
print('line',line.length,line.bounds,line.geom_type, len(line.coords))
pidx=tr.sindex.query(line,predicate='intersects')
print('candidates',len(pidx))
ints=[]
for i in pidx:
 x=line.intersection(tr.geometry.iloc[i]);
 if x.length>0: ints.append((tr.GEOID.iloc[i],x,x.length))
print('sum',sum(x[2] for x in ints),'n',len(ints),'uni',shapely.union_all([x[1] for x in ints]).length)
print('sample',[(x[0],round(x[2])) for x in ints[:10]])