import json, os, hashlib
from pathlib import Path
import geopandas as gpd, pandas as pd
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
layer=gpd.read_file(ws/'validated_facilities.gpkg',layer='validated_facilities')
report=pd.read_csv(ws/'validation.csv')
state={
 'objective':'Create projected GIS layer of source-recorded OPEN facilities attributed to Pima County, Arizona, and test preservation of those records.',
 'definitions':{'selection':'state=AZ AND county=Pima AND county_fips=4019 AND status=OPEN','population':'All supplied CSV rows matching recorded attributes; no hospital subtype restriction','target_crs':'EPSG:32612 (WGS 84 / UTM zone 12N, metres)','boundary_test':'County polygon covers point; diagnostic only, not used to exclude rows'},
 'method':'Read-only CSV selection, create lon/lat points in EPSG:4326, project and write GeoPackage, reopen, reconcile key set/attributes/types/CRS/geometry and inverse-transform coordinates; compare points with supplied Pima polygon.',
 'inputs':[{'path':'hospitals.csv','rows':1703,'sha256':hashlib.sha256((data/'hospitals.csv').read_bytes()).hexdigest(),'provenance':'supplied local input','units':'latitude/longitude in degrees; attribute fields as CSV'}, {'path':'counties.geojson','crs':'EPSG:4326','provenance':'supplied local input'}],
 'artifacts':{'validated_facilities.gpkg':{'path':'validated_facilities.gpkg','layer':'validated_facilities','features':len(layer),'crs':str(layer.crs)},'validation.csv':'validation.csv','decision_note.md':'decision_note.md','analysis.py':'analysis.py'},
 'completed_operations':['Selected 21 of 1703 source records.','Projected point locations to EPSG:32612 and wrote GeoPackage.','Reopened output and validated count, stable ID key set, all source attribute values and dtypes, CRS, point structure and inverse-projection coordinates.','Tested location coverage against supplied Pima county boundary.'],
 'verified_results':{'failed_checks':report.loc[report.status=='fail','check'].tolist(),'warnings':report.loc[report.status=='warning',['check','count','denominator']].to_dict('records'),'output_feature_count':len(layer),'output_crs':str(layer.crs)},
 'assumptions_and_limits':['CSV latitude and longitude fields are interpreted as WGS84 longitude/latitude based on coordinate values and supplied county boundary CRS; no external source metadata supplied.','The county attribution fields define selection; one selected point falls outside supplied boundary (hospital_id 7885739), retained and flagged.','This establishes preservation relative to supplied files, not real-world status, accuracy or inventory completeness.'],
 'validation_gates':{'selection_reconciled':True,'output_readback':True,'key_and_values_preserved':True,'projection_roundtrip':True,'boundary_outlier_review_flagged':True},
 'next_action':'Deliver artifacts; request authoritative location/source review for flagged boundary outlier if physical county membership is a strict requirement.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('state saved; layer',len(layer),layer.crs,'checks',len(report),'failed',len(state['verified_results']['failed_checks']))
print([(p.name,p.stat().st_size) for p in [ws/'validated_facilities.gpkg',ws/'validation.csv',ws/'decision_note.md',ws/'analysis.py',ws/'skill_task_state.json']])