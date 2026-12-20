from pathlib import Path
import os, json, pandas as pd, rasterio, geopandas as gpd
from pyproj import Proj
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
# inspect deliverables and provenance metadata, county selected geometry
for fn in ['king_terrain_cover.csv','methods.md','geographic_summary.md','skill_task_state.json']:
 p=W/fn; print(fn,p.exists(),p.stat().st_size if p.exists() else None)
with rasterio.open(D/'elevation_wa.tif') as s: print('DEM metadata',s.crs,s.res,s.nodata,s.units,s.tags(1))
with rasterio.open(D/'landcover_wa.tif') as s: print('LC metadata',s.crs,s.res,s.nodata,s.units,s.tags(1))
g=gpd.read_file(D/'counties.geojson'); k=g[(g.NAME=='King')&(g.STATEFP=='53')].to_crs('EPSG:4326'); c=k.geometry.iloc[0].centroid
for name,xy in [('centroid',(c.x,c.y)),('west',(-122.5,47.5)),('east',(-121.0,47.5)),('north',(-121.8,47.8)),('south',(-121.8,47.1))]:
 f=Proj('EPSG:5070').get_factors(*xy); print(name,'parallel',f.parallel_scale,'meridional',f.meridional_scale,'convergence',f.meridian_convergence)
print(pd.read_csv(W/'king_terrain_cover.csv').head(3).to_string(index=False))