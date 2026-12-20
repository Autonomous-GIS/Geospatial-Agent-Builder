import shutil, importlib.util
for x in ['node','chromium','chromium-browser','google-chrome','firefox']:
 print(x,shutil.which(x))
for x in ['playwright','selenium','bs4']:
 print(x,bool(importlib.util.find_spec(x)))
# source task state
import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Build a locally runnable geographic explorer for Brooklyn park properties and public-school locations with useful feature-level attributes.',
 'definitions':{'parks':'NYC Parks source records selected by borough code B; property-footprint/acquisition records, not verified public-access destinations.','schools':'600 supplied public-school location points; IDs/name/district/coordinates, not student population.','neighborhoods':'69 NTA polygons used as contextual boundaries.'},
 'method':'Export selected source fields and original EPSG:4326 geometries to local GeoJSON; render as an interactive SVG with browser-side spherical Web Mercator transformation for display, search/filter/list/detail panels; no distance or area analysis.',
 'inputs':[{'path':'../data/park_property_footprints_nyc.gpkg','crs':'EPSG:4326','source_observation_date':'not supplied','selection':'borough=B','records_selected':628},{'path':'../data/schools_brooklyn.gpkg','crs':'EPSG:4326','source_observation_date':'not supplied','records':600},{'path':'../data/nta_brooklyn.gpkg','crs':'EPSG:4326','source_observation_date':'not supplied','records':69}],
 'artifacts':['brooklyn_explorer/index.html','brooklyn_explorer/parks.geojson','brooklyn_explorer/schools.geojson','brooklyn_explorer/neighborhoods.geojson','brooklyn_explorer/README.md','brooklyn_explorer/metadata.json','brooklyn_explorer/run_local.sh'],
 'completed':['Filtered Brooklyn parks by source borough code and exported selected properties.','Created local interactive map controls and descriptive feature panels.','Checked CRS labels, feature counts, geometry validity, Brooklyn spatial coverage.'],
 'validation_gates':['Need static JS syntax and HTTP delivery checks; test browser interactions if runtime is available.'],
 'unresolved':['Original authoritative source URLs and observation/update dates absent from provided input metadata.','Park property public accessibility is not verified.','No browser runtime yet verified.'],
 'next_action':'Run static syntax, GeoJSON integrity, and local HTTP response checks; correct any issues.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('state written')