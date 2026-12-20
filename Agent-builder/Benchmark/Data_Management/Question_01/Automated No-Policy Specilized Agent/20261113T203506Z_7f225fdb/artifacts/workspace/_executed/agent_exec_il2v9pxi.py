import pandas as pd, numpy as np, os, json, re
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); p=D/'facilities_brooklyn.csv'
df=pd.read_csv(p, dtype={'uid':'string','zipcode':'string','bin':'string','bbl':'string'}, keep_default_na=True)
print('rows/cols',df.shape)
print('uid null/dupe',df.uid.isna().sum(),df.uid.duplicated().sum())
print('boro',df.boro.value_counts(dropna=False).to_dict(),'borocode',df.borocode.value_counts(dropna=False).to_dict())
print('category groups',df.facgroup.value_counts(dropna=False).to_dict())
print('optype',df.optype.value_counts(dropna=False).to_dict())
print('facdomain',df.facdomain.value_counts(dropna=False).to_dict())
print('missing key fields',df[['facname','address','latitude','longitude','facgroup','factype','optype','uid']].isna().sum().to_dict())
print('lat ranges',df.latitude.min(),df.latitude.max(),'lon ranges',df.longitude.min(),df.longitude.max())
print('bad coordinate ranges',((~df.latitude.between(40.4,41.0))|(~df.longitude.between(-74.3,-73.6))).sum())
print('geometry starts',df.geometry.astype('string').str[:16].value_counts().head(5).to_dict())
print('rows public',int(df.optype.eq('Public').sum()),'not public',int((df.optype!='Public').sum()))
print('types top',df.factype.value_counts().head(15).to_dict())
print('potential dupe names addresses',df.duplicated(['facname','address']).sum())
print('capacity summary',df.capacity.describe().to_dict())
# geographic disagreement approximate compare via pyproj if available
print('geometry null',df.geometry.isna().sum(),'non-point-ish',(~df.geometry.astype('string').str.startswith('POINT(')).sum())
# save initial task record
W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
state={'objective':'Select the most suitable supplied city-facilities source and prepare a reusable Brooklyn public-services inventory.','definitions':{'inventory_scope':'Brooklyn-located city-facility records; retain non-public operator records but expose access/operator type rather than imply public ownership','spatial_support':'facility point locations','temporal_support':'source snapshot date not supplied'},'selected_method':'Use facilities_brooklyn.csv as broad, facility-level source; retain source records/attributes, standardize geometry from explicit longitude/latitude to EPSG:4326, package as GeoPackage. Do not merge schools-only source because it is a narrower, differently modeled subset.','inputs':[{'path':str(p),'observed_rows':len(df),'units':'rows','provenance':'user-supplied; snapshot date/license not supplied'},{'path':str(D/'schools_brooklyn.gpkg'),'observed_rows':600,'units':'school points','provenance':'user-supplied'}],'verified_evidence':{'source_schema_columns':len(df.columns),'facilities_rows':len(df),'unique_uid_duplicate_count':int(df.uid.duplicated().sum()),'unique_uid_null_count':int(df.uid.isna().sum()),'borough_counts':df.boro.value_counts(dropna=False).to_dict(),'optype_counts':df.optype.value_counts(dropna=False).to_dict()},'artifacts':[],'completed_operations':['Inventoried supplied files','Inspected CSV schema/sample and GeoPackage layer/CRS/geometry'], 'unresolved_assumptions':['Source publication date, license, and authoritative update cadence are not supplied','Longitude/latitude are treated as decimal degrees from explicitly named fields; confirm source metadata before authoritative production use','Brooklyn extent represented by source boro field; no external boundary check performed'], 'validation_gates':['Verify structural fields, identifiers, coordinate ranges, missingness, and output counts','Validate output geometry CRS and reopen artifact','Preserve source lineage and document limitations'],'next_action':'Run fuller QA, create standardized GeoPackage and metadata, then reopen and verify.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2,default=str))
