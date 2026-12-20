import geopandas as gpd, os, numpy as np
base=os.environ['AGENT_DATA_DIR'];
f=gpd.read_file(os.path.join(base,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918)
t=gpd.read_file(os.path.join(base,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
s=gpd.read_file(os.path.join(base,'schools_lancaster_2021.gpkg')).to_crs(26918)
F=f.geometry.union_all()
d=s.geometry.distance(F)
print('all footprint valid',f.geometry.is_valid.all(),'all tract valid',t.geometry.is_valid.all(),'schools valid',s.geometry.is_valid.all())
print('nearest public school distance m',d.min(),'school',s.loc[d.idxmin(),'NAME'])
print('within strictly',s.geometry.within(F).sum(),'intersects',s.geometry.intersects(F).sum(),'covered',F.covers(s.geometry).sum())
print('school years',s.SCHOOLYEAR.unique(),'footprint attributes',gpd.read_file(os.path.join(base,'ida_2021_lancaster_footprint.gpkg')).drop(columns='geometry').to_dict('list'))
