import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918);fp=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918);sc=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918);u=fp.geometry.union_all()
for _,r in tr[tr.intersects(u)].iterrows():
 p=r.geometry.representative_point();ds=sc.distance(p);i=ds.idxmin();q=sc.loc[i].geometry
 print(r.NAME_x, round(p.x),round(p.y),'nearest school',sc.loc[i,'NAME'],round(ds.min()),'coords',round(q.x),round(q.y))