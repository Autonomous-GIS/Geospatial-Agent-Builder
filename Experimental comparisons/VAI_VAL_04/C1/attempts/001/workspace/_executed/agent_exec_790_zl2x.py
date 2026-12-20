import geopandas as gpd,os
x=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg'));print(x.geometry.is_valid.sum(),len(x),x.geometry.is_empty.sum())