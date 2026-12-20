import geopandas as gpd,os
from pathlib import Path
p=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'park_property_footprints_nyc.gpkg'); pb=p[p.borough.astype(str).str.upper().eq('B')].copy(); rep=pb.geometry.representative_point()
print(pb.geometry.iloc[0], 'rep',rep.iloc[0], 'nulls',pb.geometry.isna().sum(),rep.isna().sum(), 'empty',pb.geometry.is_empty.sum(),rep.is_empty.sum())
print('crs',pb.crs,rep.crs)
