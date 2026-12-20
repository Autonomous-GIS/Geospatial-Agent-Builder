import geopandas as gpd,os
x=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'watershed_boundary_a.gpkg')); h=x[x.huc12.notna()][['huc12','name','areasqkm','tohuc']].copy(); h['huc12']=h.huc12.astype(str)
# include only units present; recursively select upstreams draining to target unit outlet
selected={'020503061107'}; changed=True
while changed:
 old=len(selected)
 for _,r in h.iterrows():
  if r.tohuc in selected:selected.add(r.huc12)
 changed=len(selected)>old
z=h[h.huc12.isin(selected)]
print('units found',len(z),'sum areas km2',z.areasqkm.sum(),'mi2',z.areasqkm.sum()/2.58999)
print(z[['huc12','name','areasqkm','tohuc']].sort_values('huc12').to_string(index=False))
# basin partial to station point location in target
