import os, json, hashlib, pathlib, platform
from datetime import datetime, timezone
import geopandas as gpd, pandas as pd, numpy as np, shapely, pyogrio
from shapely.geometry import GeometryCollection, MultiLineString
from shapely.ops import unary_union
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
roads_path=base/'roads_az.gpkg'; tracts_path=base/'tracts_az.gpkg'
def sha256(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for ch in iter(lambda:f.read(1024*1024),b''): h.update(ch)
 return h.hexdigest()
state={'objective':'Create reproducible Maricopa County, Arizona tract-level inventory of mapped road linework; deliver GPKG, tract CSV, preparation notes.',
 'definitions':{'tract_universe':'tracts_az.gpkg tracts where STATEFP=04 and COUNTYFP=013 (Maricopa County), all 1009 source tracts', 'road_universe':'all roads_az.gpkg roads spatially intersecting Maricopa tract polygons; county_geoid is retained as source information, not a filter', 'inventory_measure':'sum of planar clipped line lengths in EPSG:26912, by tract; source road features are not deduplicated', 'spatial_output':'line intersection of each mapped source road feature with each tract polygon; one row per source-feature/tract pair, retaining original attributes with road_ prefix'},
 'inputs':{'roads':{'path':str(roads_path),'layer':'roads','features':480810,'crs':'EPSG:4326','sha256':sha256(roads_path),'date_or_vintage':'not provided in local metadata'},'tracts':{'path':str(tracts_path),'layer':'tracts','features':1765,'crs':'EPSG:4326','sha256':sha256(tracts_path),'date_or_vintage':'not provided in local metadata'}},
 'method':'Filter census tracts by state/county codes, project to NAD83 / UTM zone 12N (EPSG:26912), spatially intersect road lines with tract polygons; do not snap, repair, deduplicate, or infer connectivity.',
 'software':{'python':platform.python_version(),'geopandas':gpd.__version__,'shapely':shapely.__version__,'pyogrio':pyogrio.__version__},
 'completed_operations':['Inspected source layers, schemas, geometry types, bounds, nulls, validity and CRS.'],
 'unresolved_assumptions':['Source data dates, positional accuracy and authoritative provenance are unavailable from local GeoPackage metadata.','Roads are counted as mapped source linework; overlapping/coincident records and separate carriageways are retained.','Lengths are planar projected lengths; linework exactly along a shared tract boundary can be counted in each intersected tract.'],
 'validation_gates':{'roundtrip':'pending','counts':'pending','geometry':'pending','lengths':'pending'},'artifacts':{}}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state written')