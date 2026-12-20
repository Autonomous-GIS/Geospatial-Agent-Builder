from pathlib import Path
import os,json,hashlib,geopandas as gpd,fiona,threading,http.server,socketserver,urllib.request,time,re,subprocess,sys
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
# HTTP smoke test all application resources via a local static server
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
handler=lambda *args,**kwargs: Quiet(*args,directory=str(W),**kwargs)
server=socketserver.TCPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start();port=server.server_address[1]
http_results=[]
for fn in ['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json']:
 with urllib.request.urlopen(f'http://127.0.0.1:{port}/{fn}') as r: data=r.read();http_results.append({'file':fn,'status':r.status,'bytes':len(data),'content_type':r.headers.get_content_type()})
server.shutdown()
# coordinate count and extents
source_layers={'parks':gpd.read_file(D/'park_property_footprints_nyc.gpkg'),'schools':gpd.read_file(D/'schools_brooklyn.gpkg'),'neighborhoods':gpd.read_file(D/'nta_brooklyn.gpkg')}
def coords_count(obj):
 if isinstance(obj,list):
  if obj and isinstance(obj[0],(int,float)):return 1
  return sum(coords_count(x) for x in obj)
 return 0
coord_counts={name:sum(coords_count(g.__geo_interface__['features'][i]['geometry']['coordinates']) if False else coords_count(g.geometry.iloc[i].__geo_interface__['coordinates']) for i in range(len(g))) for name,g in source_layers.items()}
# summaries/membership
pm=json.loads((W/'park_nta_membership.json').read_text());sm=json.loads((W/'school_nta_membership.json').read_text());nt=gpd.read_file(W/'neighborhoods.geojson')
park_pairs=sum(map(len,pm.values()));school_pairs=sum(map(len,sm.values()))
report={'title':'Local park-property and public-school explorer: validation report','status':'Built; data integrity and static delivery checks passed. Interactive browser testing remains unverified in this environment.','inputs':{'parks':{'file':'park_property_footprints_nyc.gpkg','layer':'park_property_footprints_nyc','count':2061,'fields':37,'crs':'EPSG:4326','geometry':'MultiPolygon'},'schools':{'file':'schools_brooklyn.gpkg','layer':'schools_brooklyn','count':600,'fields':7,'crs':'EPSG:4326','geometry':'Point'},'neighborhoods':{'file':'nta_brooklyn.gpkg','layer':'nta_brooklyn','count':69,'fields':15,'crs':'EPSG:4326','geometry':'MultiPolygon'}},'integrity_checks':{'roundtrip':{'feature_counts':'all exact','attribute_field_sets':'all exact','attribute_values':'all values matched after JSON date/null serialization','geometries':'all exact (Shapely equals_exact tolerance 0) in EPSG:4326','unique_ids':'park :id 2061/2061, park objectid 2061/2061, schools ATS 600/600, NTA nta2020 69/69','valid_geometries':'parks 2061/2061, schools 600/600, NTAs 69/69','school_lat_lon':'all 600 geometry x/y values equal supplied Longitude/Latitude attributes'},'spatial_filters':{'park_rule':'footprint intersects NTA; join performed on supplied EPSG:4326 geometries','park_membership_pairs':park_pairs,'distinct_park_records_intersecting_Brooklyn':632,'NTAs_with_park_records':len(pm),'school_rule':'school point within NTA','school_membership_pairs':school_pairs,'distinct_schools_assigned':len(set(x for v in sm.values() for x in v)),'NTAs_with_schools':len(sm),'no_school_NTAs':69-len(sm),'sample_views':{'Greenpoint BK0101':{'park_records':len(pm.get('BK0101',[])),'schools':len(sm.get('BK0101',[]))},'Williamsburg BK0102':{'park_records':len(pm.get('BK0102',[])),'schools':len(sm.get('BK0102',[]))}}},'full_extent':'all 2,061 NYC park footprints, 600 Brooklyn school points and 69 Brooklyn NTA polygons are included; initial/reset view fits combined NYC park bounds','payload_bytes':{fn:(W/fn).stat().st_size for fn in ['parks.geojson','schools.geojson','neighborhoods.geojson','park_nta_membership.json','school_nta_membership.json','nta_label_points.json']},'coordinate_counts':coord_counts},'delivery_checks':{'js_syntax':'inline JavaScript parsed successfully via GJS new Function syntax check','static_http':http_results,'external_dependencies':'none; no external basemap or library','browser_runtime':'not tested: Firefox executable is a Snap shim requiring snap installation, and no browser automation driver is available'},'known_limits':['Park property/acquisition does not certify public access; app labels it explicitly.','Neighborhood park totals count source footprints intersecting each NTA. Boundary-crossing properties may be counted in multiple neighborhood views; complete source polygon is retained and not clipped.','Neighborhood school counts are point-in-polygon assignments, not school populations or capacity.','EPSG:4326 source coordinates are rendered in Web Mercator for display. No screen-distance or area measurement is provided.','Offline base display uses supplied NTA boundaries rather than streets/imagery.','Browser performance, assistive technology behavior and full accessibility are not empirically tested; responsive/keyboard affordances are provided but require user testing.','GeoJSON date-time fields are represented as ISO strings; missing values as JSON null. Original source GPKGs remain unchanged.']}
(W/'evaluation_report.json').write_text(json.dumps(report,indent=2))
readme='''# Brooklyn Parks & Public Schools Explorer

A self-contained local Web GIS viewer for the supplied GeoPackages. It has no tile, map-library, or other external network dependency. The app loads the full prepared GeoJSON layers in the browser, draws them on a responsive canvas, and lets users pan/zoom, toggle layers, search records, inspect every supplied attribute, and select a Brooklyn neighborhood.

## Run locally

Keep `index.html` and all `.geojson` / membership `.json` files together. From this directory run:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8000/>. A local HTTP server is needed because browsers restrict `fetch()` from `file://` URLs. No internet connection is needed. The supplied GeoPackages are not modified.

## Included layers and representation

- `parks.geojson`: 2,061 NYC Parks property/acquisition footprint records (37 source properties each), all 5 boroughs; EPSG:4326 MultiPolygons.
- `schools.geojson`: 600 supplied Brooklyn school point records (7 source properties each); EPSG:4326 Points.
- `neighborhoods.geojson`: 69 Brooklyn 2020 NTA polygons (15 source properties each); EPSG:4326 MultiPolygons.
- `park_nta_membership.json`: neighborhood -> source park `:id` list; spatial association is footprint `intersects` NTA.
- `school_nta_membership.json`: neighborhood -> school `ATS` list; assignment is point `within` NTA.
- `nta_label_points.json`: representative-point label locations, only for cartographic labeling.

The GeoJSON conversion retains each source feature, all source attribute names and values, and the exact source geometry coordinates (validated against the source geometries). Source date-time values are serialized as ISO strings and missing attributes as JSON `null`. JSON is longitude/latitude order. The canvas projects the supplied EPSG:4326 coordinates to Web Mercator for display only.

## How to read the map

The “All supplied data” view shows the full extent of the NYC park layer, alongside all Brooklyn school points and all Brooklyn NTA outlines. Selecting an NTA filters park records by **intersection** and schools by **point within**. The full source park geometry is still drawn, rather than clipped to the neighborhood; a footprint crossing an NTA boundary can therefore appear in more than one neighborhood view and contribute to more than one selected-view count. This is a record explorer, not an areal summary or unique-site count across neighborhoods.

A park-property/acquisition record is not proof of public access. The school points are records, not enrollment/population or capacity. Zero matches indicate no associated source record under the stated predicate; they do not imply missing/unknown data. No distances or areas are calculated. This offline app uses the supplied neighborhood boundaries for geographic context, not streets or imagery.

## Evaluation

See `evaluation_report.json` for the validation detail. In brief, all 2,730 source features were read back from the published GeoJSON with matching counts, fields and values; geometries were exactly equal in EPSG:4326; identifiers were unique; and all geometries were valid. The generated neighborhood indexes contain 688 park/NTA intersection pairs (632 distinct park records intersect Brooklyn) and 600 school/NTA within assignments. Greenpoint resolves to 14 park records and 5 school points; Williamsburg to 32 and 11. The full dataset is about 9.7 MB of GeoJSON plus small membership indexes, with all geometries rendered client-side and no generalization or clipping.

JavaScript syntax and local HTTP delivery of every required file were checked. A live browser session, actual redraw/interaction timing, screen-reader workflow, assistive technology and user testing were not available in this environment; visual/operational performance and accessibility therefore remain unverified. The layout includes responsive stacking, keyboard zoom/pan, native form controls, focus indicators, and a selectable record list, but those are not a conformance claim.
'''
(W/'README_explorer.md').write_text(readme)
print('http',http_results)
print('coords',coord_counts,'report',W/'evaluation_report.json')