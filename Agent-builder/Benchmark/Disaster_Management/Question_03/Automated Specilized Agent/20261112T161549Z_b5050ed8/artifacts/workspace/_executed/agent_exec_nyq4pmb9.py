import os, json, geopandas as gpd, pandas as pd, numpy as np
from shapely.ops import unary_union
from pyproj import datadir
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
os.makedirs(W,exist_ok=True)
state={"objective":"Create a retrospective internal incident map and situation report for supplied 2021 Hurricane Ida flooding data in Lancaster, Pennsylvania.","definitions":{"spatial_support":"Lancaster County census tracts from 2020 population file; provided flood polygons; 2021 school point inventory.","hazard":"Provided Ida 2021 Lancaster polygon footprint (29 polygons, gridcode=1); source method/date/resolution not documented in file.","exposure":"Area-weighted tract population estimate under a uniform-within-tract assumption; school points intersecting footprint.","temporal_support":"Population 2020; schools 2020-21; gauge daily values Aug-Nov 2021, exact event observation timestamp not specified."},"selected_method":"Inspect provided GeoPackages/CSV; use geometry overlay in local projected CRS EPSG:26918; calculate polygon area, intersections with tract boundaries and points, tract population proportional to footprint area; summarize daily gauge series around event dates. Results are screening, not confirmed impacts.","inputs":[],"verified_evidence":[],"completed_operations":[],"unresolved_assumptions":["Footprint source, derivation, resolution, event timing and inundation meaning unavailable.","Gauge location/station metadata missing; daily discharge values cannot be interpreted as local flood stage or depth.","Uniform population distribution within tracts assumed only for an approximate exposure estimate."],"validation_gates":["Check CRS, geometry validity, spatial bounds, overlay and count reconciliation.","Distinguish estimated exposure from verified impacted population/assets.","Report missing provenance/temporal support and non-operational interpretation."],"next_action":"Complete spatial overlay, event-week gauge summary, validate counts, generate map and PDF situation report."}
for fn in os.listdir(D):
 p=os.path.join(D,fn)
 state['inputs'].append({'path':p,'filename':fn,'provenance':'User-provided project data directory; embedded metadata/provenance not yet verified'})
# Fix bad pyproj data dir warning via system data directory
from pyproj import datadir as pd
pd.set_data_dir('/usr/share/proj')
files={f:os.path.join(D,f) for f in os.listdir(D)}
foot=gpd.read_file(files['ida_2021_lancaster_footprint.gpkg'])
tract=gpd.read_file(files['lancaster_2020_population_tracts.gpkg'])
sch=gpd.read_file(files['schools_lancaster_2021.gpkg'])
print('valid geom',foot.geometry.is_valid.all(),tract.geometry.is_valid.all(),sch.geometry.is_valid.all())
for name,g in [('foot',foot),('tract',tract),('sch',sch)]:
 print(name,g.crs,g.total_bounds)
footp=foot.to_crs(26918); trp=tract.to_crs(26918); shp=sch.to_crs(26918)
print('proj bounds',footp.total_bounds, 'area total sqm',footp.area.sum(),'union sqkm',footp.geometry.union_all().area/1e6)
print('geom overlaps parts?',footp.geometry.union_all().geom_type, 'parts',len(list(footp.geometry.union_all().geoms)) if hasattr(footp.geometry.union_all(),'geoms') else 1)
# Overlay allocate population by intersection area / tract area. Geometry intersection individually and union footprint for unique area.
fu=footp.geometry.union_all()
trp['pop2020']=pd.to_numeric(trp['P1_001N'])
trp['area_sqkm']=trp.area/1e6
trp['intersect_sqkm']=trp.geometry.intersection(fu).area/1e6
trp['frac_area']=trp['intersect_sqkm']/trp['area_sqkm']
trp['estimated_pop_in_footprint']=trp['pop2020']*trp['frac_area']
ex=trp[trp.intersect_sqkm>0].sort_values('estimated_pop_in_footprint',ascending=False)
print('intersecting tracts',len(ex),'estimated total',ex.estimated_pop_in_footprint.sum())
print(ex[['GEOID','NAMELSAD','pop2020','area_sqkm','intersect_sqkm','frac_area','estimated_pop_in_footprint']].to_string(index=False))
# Schools point intersections, all and names
school_hits=shp[shp.geometry.intersects(fu)].copy()
print('schools hits',len(school_hits),school_hits[['NAME','CITY','STREET','SCHOOLYEAR']].to_string(index=False))
# Whole campus not polygons, point inventory. gauge
q=pd.read_csv(files['conestoga_gauge_daily_2021.csv'],parse_dates=['date'])
print('gauge dates',q.date.min(),q.date.max(),'unique dates',q.date.nunique(),'site',q.site_no.unique())
print('max all',q.loc[q.discharge_cfs.idxmax()].to_dict())
print('event timeline')
print(q[(q.date>='2021-08-28')&(q.date<='2021-09-05')][['date','discharge_cfs','119618_00060_00003_cd']].to_string(index=False))
print('top 10',q.nlargest(10,'discharge_cfs')[['date','discharge_cfs']].to_string(index=False))
# save with paths and summary
state['completed_operations']=['Inspected four provided source files; identified three GeoPackage layers and a daily gauge CSV.','Reprojected hazard, tract, and school layers to EPSG:26918 after selecting available system PROJ database.','Checked validity and computed unique footprint area, tract intersections, proportional population estimate and point-in-footprint school check.','Inspected gauge daily series around Ida date window and series maximum.']
state['verified_evidence']=[{'evidence':'Footprint has 29 polygons, CRS EPSG:4326 and gridcode=1; footprint lies within central Lancaster County bounds.','source':files['ida_2021_lancaster_footprint.gpkg']},{'evidence':'Population layer has 116 census tracts, EPSG:4269, variable P1_001N; school layer has 114 point records, school year 2020-21.','source':[files['lancaster_2020_population_tracts.gpkg'],files['schools_lancaster_2021.gpkg']]},{'evidence':'Gauge table has daily discharge values, site_no 1576500, coverage 2021-08-01 through 2021-11-30.','source':files['conestoga_gauge_daily_2021.csv']}]
state['next_action']='Generate cartographic PNG/PDF and concise PDF situation report; validate exported files and retain calculation table.'
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
print('state saved',os.path.join(W,'skill_task_state.json'))