import geopandas as gpd,os,itertools
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).reset_index(drop=True)
areas=[]
for i in range(len(t)):
 for j in range(i+1,len(t)):
  a=t.geometry.iloc[i].intersection(t.geometry.iloc[j]).area
  if a>1: areas.append((a/1e6,t.GEOID.iloc[i],t.GEOID.iloc[j]))
print('overlap areas >1sqm',len(areas), sorted(areas,reverse=True)[:10], 'sum',sum(a[0] for a in areas))
print('valid',t.geometry.is_valid.all())
