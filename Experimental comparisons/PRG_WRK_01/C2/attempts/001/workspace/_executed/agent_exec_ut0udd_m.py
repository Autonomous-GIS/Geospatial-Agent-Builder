import geopandas as gpd, os
from pathlib import Path
src=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'); src=src[src.STATEFP.astype(str)=='12'].copy(); src['GEOID']=src.GEOID.astype(str)
out=gpd.read_file(Path(os.environ['AGENT_WORKSPACE'])/'fl_county_poverty.gpkg',layer='fl_county_poverty').set_index('GEOID')
src=src.set_index('GEOID')
print('geometry equal keys',src.index.equals(out.index) if list(src.index)==list(out.index) else False,'topological equal all',all(src.loc[k].geometry.equals(out.loc[k].geometry) for k in src.index))
print('crs source',src.crs,'crs output',out.crs)
