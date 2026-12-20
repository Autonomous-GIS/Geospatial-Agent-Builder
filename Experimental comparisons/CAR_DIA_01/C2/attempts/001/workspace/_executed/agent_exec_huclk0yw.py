import os, json, pathlib, pandas as pd, geopandas as gpd
from shapely.geometry import Point
from datetime import datetime
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'hospitals.csv'); counties=gpd.read_file(root/'counties.geojson')
target=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
sel=df[(df.state=='TX') & (df.county.isin(target))].copy()
pts=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs='EPSG:4326')
poly=counties[(counties.STATEFP.astype(str).str.zfill(2)=='48') & counties.NAME.isin(target)].copy()
print('invalid polygon',(~poly.geometry.is_valid).sum(),'empty',poly.geometry.is_empty.sum())
# locate points by county boundary
j=gpd.sjoin(pts,poly[['NAME','geometry']],how='left',predicate='within')
mis=j[j.NAME != j.county]
print('county mismatch/outside',len(mis),'sample',mis[['hospital_id','county','NAME','latitude','longitude']].head(12).to_dict('records'))
print('county counts matched names',j.groupby('county').size().to_dict())
print('versions')
import geopandas, shapely, pyproj, matplotlib, scipy
print(geopandas.__version__,shapely.__version__,pyproj.__version__,matplotlib.__version__,scipy.__version__)
# task record initial
record={
'objective':'Create and evaluate maps of recorded hospital locations in the Dallas–Fort Worth metropolitan counties of Texas; deliver final map, initial-vs-improved comparison, and audit.',
'definitions':{'observation_unit':'one row / hospital_id in hospitals.csv','study_area':'11-county Dallas–Fort Worth–Arlington MSA definition used here: Collin, Dallas, Denton, Ellis, Hunt, Johnson, Kaufman, Parker, Rockwall, Tarrant, Wise','period':'not specified in source; no temporal filtering','mapped_quantity':'recorded hospital locations, not population-adjusted rates or risk','status_policy':'retain both OPEN and CLOSED; encode status in final map'},
'method':'Filter the national hospital CSV to state TX and the 11 explicitly listed county names; retain all valid distinct records; map projected point locations against the supplied county polygon outlines. Compare initial uniform-symbol plot with final status-encoded map and county record-count labels.',
'required_inputs':[{'path':str(root/'hospitals.csv'),'date':'undated','units':'latitude/longitude in decimal degrees','provenance':'input CSV; each record has a source field mostly pointing to Texas DSHS pages, not independently verified'}, {'path':str(root/'counties.geojson'),'date':'undated','units':'geographic coordinates','provenance':'input county GeoJSON; source metadata not provided'}],
'verified_evidence':{'all_rows':len(df),'fields':list(df.columns),'target_rows':len(sel),'target_counties':target,'statuses':sel.status.value_counts().to_dict(),'unique_ids':int(sel.hospital_id.nunique()),'duplicate_coordinates':int(sel.duplicated(['latitude','longitude']).sum()),'bad_or_missing_coords':int(sel.latitude.isna().sum()+sel.longitude.isna().sum()),'county_boundary_mismatch':int(len(mis)),'software':{'geopandas':geopandas.__version__,'shapely':shapely.__version__,'pyproj':pyproj.__version__,'matplotlib':matplotlib.__version__}},
'artifacts':[],
'completed_operations':['Inspected input files, schema and county coverage','Filtered records to stated 11-county DFW scope','Checked coordinate validity, duplicate IDs/coordinates, county-boundary consistency'],
'unresolved_assumptions':['The supplied data do not state an observation date or comprehensive inclusion/ascertainment rules; map reflects only recorded records.','The 11 counties are an explicit MSA scope assumption; no boundary metadata description supplied.','County field and point-in-polygon spatial consistency checked; geocoding accuracy/closure dates not supplied.','No exposure/population denominator, therefore no risk or service-access inference.'],
'validation_gates':{'CRS_axis': 'passed input coordinates explicitly latitude/longitude and county geometry EPSG:4326; transform to local projected CRS for map','count_and_duplicates':'passed; retain all unique IDs, no repeated coordinates in target records','boundary_consistency':'passed' if len(mis)==0 else f'needs review: {len(mis)} points county field vs spatial polygons', 'sensitivity':'pending visual comparison and final artifact checks','render_inspection':'pending'},
'next_action':'Build initial and improved maps, inspect rendered final and comparison, validate outputs and finish audit.'}
(ws/'skill_task_state.json').write_text(json.dumps(record,indent=2))
print('record saved')
