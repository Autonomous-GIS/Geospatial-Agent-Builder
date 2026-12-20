import os, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'D02_regional.gpkg'
g=gpd.read_file(p)
print(g['FLD_ZONE'].value_counts(dropna=False).to_string())
print('\nsubtype',g['ZONE_SUBTY'].value_counts(dropna=False).head(20).to_string())
print('\nDFIRM',g['DFIRM_ID'].value_counts(dropna=False).to_string())
print('\nsource_layer',g['source_layer'].value_counts(dropna=False).to_string())
print('\nvalid',g.geometry.is_valid.sum(),'/',len(g),'empty',g.geometry.is_empty.sum())
print('geom types',g.geom_type.value_counts().to_dict())
print('area CRS?',g.crs)
