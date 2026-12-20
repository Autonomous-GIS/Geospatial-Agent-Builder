import geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
g=gpd.read_file(p)
sel=g[(g.STATEFP=='12') & g.NAME.isin(['Miami-Dade','Broward','Palm Beach'])]
print(sel[['GEOID','NAME','CENSUSAREA']].to_string(index=False))
print(sel.geometry.area.to_list())
print('bounds',sel.total_bounds)
