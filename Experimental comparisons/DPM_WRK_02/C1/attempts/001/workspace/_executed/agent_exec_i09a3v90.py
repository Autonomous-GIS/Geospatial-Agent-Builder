import geopandas as gpd,os,shapely
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg');t=gpd.read_file(p,layer='tracts');t=t[t.GEOID.str.startswith('04013')].reset_index(drop=True).to_crs(26912)
for a,b in [(0,1)]: pass
s=t.sindex
pairs=s.query(t.geometry,predicate='intersects')
areas=[]
for i,j in zip(*pairs):
 if i<j:
  a=t.geometry.iloc[i].intersection(t.geometry.iloc[j]).area
  if a>1: areas.append((a,t.GEOID.iloc[i],t.GEOID.iloc[j]))
print('overlap pairs >1sqm',len(areas),'max',sorted(areas,reverse=True)[:8])
# for top road candidate intersecting tract overlapping areas count
