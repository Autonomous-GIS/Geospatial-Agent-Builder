import geopandas as gpd, os
b=os.environ['AGENT_DATA_DIR']; f=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918); F=f.geometry.union_all(); t=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
t['a']=t.geometry.intersection(F).area
h=t[t.a>0].copy(); h['popn']=h['P1_001N'].astype(float); h['est_poly']=h.popn*h.a/h.geometry.area; h['est_ALAND']=h.popn*h.a/h['ALAND'].astype(float)
print(h[['GEOID','P1_001N','a','ALAND','est_poly','est_ALAND']].to_string(index=False));print('sums',h.est_poly.sum(),h.est_ALAND.sum());print('relative area differences',((h.geometry.area-h['ALAND'])/h['ALAND']).round(4).to_list())