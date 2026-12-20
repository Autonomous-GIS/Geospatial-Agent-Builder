import geopandas as gpd, os
b=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'park_property_area_nta.gpkg')); b=b[b.boroname.eq('Brooklyn')]
for c in ['shape_area','park_property_m2','total_population_estimate','park_property_fraction']: print(c,b[c].dtype,b[c].head().tolist())