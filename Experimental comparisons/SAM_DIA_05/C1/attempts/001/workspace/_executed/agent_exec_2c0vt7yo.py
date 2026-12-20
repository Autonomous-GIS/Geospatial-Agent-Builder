import os, json
from pathlib import Path
import geopandas as gpd, pandas as pd
from datetime import date
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
tr=gpd.read_file(p/'tracts_az.gpkg',where="COUNTYFP = '013'")
rd=gpd.read_file(p/'roads_az.gpkg',where="county_geoid = '04013'")
print('tracts',len(tr),'roads county tagged',len(rd),'geom types',rd.geom_type.value_counts().to_dict())
print('tract geoid unique',tr.GEOID.nunique(),'area ALAND range',tr.ALAND.min(),tr.ALAND.max())
print('road class mtfcc',rd.MTFCC.value_counts().head(20).to_dict())
print('rttyp',rd.RTTYP.value_counts(dropna=False).to_dict())
print('linearid duplicated rows/count',rd.LINEARID.duplicated(keep=False).sum(),rd.LINEARID.nunique())
print('raw duplicates geometry',rd.geometry.duplicated().sum())
state={'objective':'Diagnose unusually high tract-level mapped road-density values in Maricopa County, AZ; distinguish road concentration, tract geometry/area, and boundary accounting; provide interpretable tract comparison.','definitions':{'measure':'Total mapped road centerline length clipped to tract divided by Census tract land area; km road per km² land.','geography':'Maricopa County census tracts, county FIPS 04013.','inputs':{'tracts_az.gpkg':'Read-only source, EPSG:4326; Census tract polygons with ALAND (m²).','roads_az.gpkg':'Read-only source, EPSG:4326; LineStrings with LINEARID, RTTYP, MTFCC, county_geoid.'},'date':'Input vintage not stated in supplied files.'},'selected_method':'Project to NAD83 / UTM zone 12N (EPSG:26912); intersect road lines with tract polygons, sum metric lengths and divide by polygon geometry area; evaluate county-tagged versus spatially clipped roads, duplicates, area and boundary assignment.','required_inputs':['tracts_az.gpkg','roads_az.gpkg'],'verified_evidence':{'tract_count':len(tr),'road_rows_county_tagged':len(rd),'tract_crs':str(tr.crs),'road_crs':str(rd.crs),'road_class_counts':rd.MTFCC.value_counts().to_dict(),'road_DUP_linearid_rows':int(rd.LINEARID.duplicated(keep=False).sum())},'artifacts':[],'completed_operations':['Inspected available local files, layers, schemas, CRS, and Maricopa county subset.'],'unresolved_assumptions':['Road layer vintage and inclusion/exclusion rules not supplied.','Need verify county-tag subset vs spatial selection and assess shared-boundary assignment.'],'validation_gates':['Projected metric lengths/areas','Independent road length reconciliation','Inspect extreme numerator and denominator','Assess duplicates and shared tract-boundary accounting','Traceable flags and reproducible outputs'],'next_action':'Run projected, tract-clipped density analysis; quantify robust extremes and boundary sensitivity.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
