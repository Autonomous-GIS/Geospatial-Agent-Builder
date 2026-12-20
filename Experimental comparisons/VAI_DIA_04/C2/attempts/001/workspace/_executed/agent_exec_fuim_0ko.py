import os, geopandas as gpd, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); gp=root/'roads_pa.gpkg'; js=json.loads((root/'counties.geojson').read_text())
f=next(f for f in js['features'] if f['properties'].get('GEOID')=='42027')
bnd=gpd.GeoDataFrame([f['properties']],geometry=[f['geometry']],crs='OGC:CRS84').to_crs('EPSG:4326')
print('bounds',bnd.total_bounds,'valid',bnd.geometry.is_valid.iloc[0],bnd.geometry.area.iloc[0])
# attribute assigned; spatial bbox of boundary
roads_attr=gpd.read_file(gp,layer='roads',where="county_geoid = '42027'",engine='pyogrio')
print('attribute rows',len(roads_attr),roads_attr.crs,roads_attr.geometry.geom_type.value_counts().to_dict())
# bbox roads candidates
roads_box=gpd.read_file(gp,layer='roads',bbox=tuple(bnd.total_bounds),engine='pyogrio')
print('bbox rows',len(roads_box),'county group',roads_box.county_geoid.value_counts().head(15).to_dict())
print('bbox states',roads_box.state_code.value_counts().to_dict())
