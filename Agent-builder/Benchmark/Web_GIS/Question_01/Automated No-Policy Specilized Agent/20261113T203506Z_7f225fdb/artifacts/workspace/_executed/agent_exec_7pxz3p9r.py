from pathlib import Path
import os, json, html, re
import geopandas as gpd
from shapely.geometry import mapping
from shapely.validation import make_valid
import pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True)
D=Path(os.environ['AGENT_DATA_DIR'])
# Read and validate data, retain actual supplied CRS (EPSG:4326)
parks=gpd.read_file(D/'park_property_footprints_nyc.gpkg')
parks=parks[parks['borough'].astype(str).str.upper().eq('B')].copy()
schools=gpd.read_file(D/'schools_brooklyn.gpkg')
nta=gpd.read_file(D/'nta_brooklyn.gpkg')
# Keep view-friendly attributes and simplify only polygon display geometry in degrees (~few metres); no analysis is performed on simplified output.
def clean_geojson(gdf, cols, simplify=None):
    feats=[]
    for _,r in gdf.iterrows():
        geom=r.geometry
        if geom is None or geom.is_empty: continue
        if not geom.is_valid: geom=make_valid(geom)
        if simplify:
            geom=geom.simplify(simplify,preserve_topology=True)
        props={}
        for c in cols:
            v=r.get(c)
            if pd.isna(v): v=None
            elif hasattr(v,'isoformat'): v=v.isoformat()
            elif not isinstance(v,(str,int,float,bool,list,dict)): v=str(v)
            props[c]=v
        feats.append({'type':'Feature','geometry':mapping(geom),'properties':props})
    return {'type':'FeatureCollection','features':feats}
park_cols=['name311','typecategory','subcategory','acres','address','location','jurisdiction','waterfront','zipcode','acquisitiondate','park_data_semantics']
school_cols=['Name','ATS','Building_C','Location_C','Geographic']
nta_cols=['ntaname','ntaabbrev','nta2020','cdtaname']
park_fc=clean_geojson(parks,park_cols,simplify=0.000015)
school_fc=clean_geojson(schools,school_cols)
nta_fc=clean_geojson(nta,nta_cols,simplify=0.00002)
for name,fc in [('parks.geojson',park_fc),('schools.geojson',school_fc),('neighborhoods.geojson',nta_fc)]:
    (W/name).write_text(json.dumps(fc,separators=(',',':'),ensure_ascii=False))
    print(name,len(fc['features']),(W/name).stat().st_size)
# task record
state={'objective':'Build a local browser-based geographic explorer of Brooklyn parks and public schools with useful feature information.',
'definitions':{'parks':'Features in supplied park_property_footprints_nyc.gpkg where borough=B; park property footprints, not a guarantee of public access.','schools':'All point features in supplied schools_brooklyn.gpkg.','neighborhoods':'All polygons in supplied nta_brooklyn.gpkg; contextual overlay.','CRS':'All source GeoPackages report EPSG:4326; exported GeoJSON remains longitude/latitude.'},
'method':'Static Leaflet web map reading local GeoJSON; client-side search/filter/detail; park polygons, school points and optional neighborhood boundaries. No spatial proximity or access analysis.',
'required_inputs':[{'path':'data/park_property_footprints_nyc.gpkg','features':2061,'use':'filtered to borough B; EPSG:4326','provenance':'provided project input; publication date/source metadata not verified'}, {'path':'data/schools_brooklyn.gpkg','features':600,'use':'all points; EPSG:4326','provenance':'provided project input; publication date/source metadata not verified'}, {'path':'data/nta_brooklyn.gpkg','features':69,'use':'all neighborhood polygons; EPSG:4326','provenance':'provided project input; publication date/source metadata not verified'}],
'artifacts':['Workspace/index.html','Workspace/parks.geojson','Workspace/schools.geojson','Workspace/neighborhoods.geojson','Workspace/README.md'],
'completed_operations':['Inspected GeoPackage layers, schemas, feature counts and declared CRS.','Filtered park records to borough code B (Brooklyn): 628 features; school points 600; NTA polygons 69.','Exported selected display attributes; simplified polygon geometry for rendering only with topology preservation.'],
'assumptions':['Local use via a simple HTTP server; internet is used by default for Leaflet CDN and OpenStreetMap basemap.','Datasets are treated as supplied snapshots; no freshness claim is made.'],
'unresolved':['Source publication/update dates and full upstream citations are not present/verified.','Public accessibility/opening hours and school operational status are not encoded/verified.'],
'validation_gates':['Confirm all output features remain in GeoJSON EPSG:4326 and geometries valid.','Confirm park borough filter and counts.','Functional browser test not available in this execution environment.'],
'next_action':'Deliver files and local run instructions; recommend browser validation.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))