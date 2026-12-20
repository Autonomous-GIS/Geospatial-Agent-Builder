import os,geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in ['nta_brooklyn.gpkg','school_summary_a.gpkg','school_summary_b.gpkg']:
 x=gpd.read_file(os.path.join(base,f)); print(f,x.crs,x.geom_type.value_counts().to_dict(),x.geometry.iloc[0].bounds,x.geometry.iloc[0].area,x.geometry.is_valid.sum())
