import geopandas as gpd, json, os, sys, shapely
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
g=gpd.read_file(p)
print('shape',g.shape,'crs',g.crs,'geomcol',g.geometry.name)
print('columns',g.columns.tolist())
print('types',g.geom_type.value_counts(dropna=False).to_dict())
print('null',g.geometry.isna().sum(),'empty',g.geometry.is_empty.sum(),'invalid',(~g.geometry.is_valid).sum())
print('bounds',g.total_bounds)
print(g.drop(columns=g.geometry.name).head(8).to_string(index=False))
print('versions',gpd.__version__,shapely.__version__)
