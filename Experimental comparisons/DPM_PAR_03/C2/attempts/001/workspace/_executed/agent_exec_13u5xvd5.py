import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
state={
 'objective':'Build a Pinal County, Arizona tract-to-ACS CSV and audit agreement among supplied tract identifiers, conflicts, and unmatched records.',
 'definitions':{'geography':'Census-tract polygons identified by source GeoPackage state/county codes 04/021; tract identity key is text GEOID.','ACS_support':'Supplied ACS-like Arizona tract table; estimate year/vintage and original extraction provenance are not provided.','county_selection':'Arizona Pinal by polygon state/county codes (04/021); ACS audit candidates selected if any of component county, GEOID prefix, or NAME claims Pinal.'},
 'selected_method':'Preserve all identifiers as text. Validate ACS GEOID against state+county+tract; compare full exact GEOIDs, tract display labels, county labels, and geometry table codes. Outer one-to-one join Pinal polygon records with all ACS records making any Pinal claim, retain unmatched and conflicting claims; use polygon GEOID as geographic anchor.',
 'inputs':[{'path':'tracts_az.gpkg','source_layer':'tracts','known_metadata':'EPSG:4326; schema contains Census-style codes and GEOID; source date/authority not supplied.'},{'path':'acs_az.csv','known_metadata':'1,765 Arizona tract rows; code-like fields read as text; ACS estimate vintage/provenance not supplied.'}],
 'verified_evidence':[], 'completed_operations':[], 'unresolved_assumptions':['Cannot verify official source authority, boundary vintage, ACS estimate year, or whether ACS and tract geometry are same vintage from local metadata alone.'],
 'validation_gates':['Text preservation and component/GEOID consistency','Uniqueness/cardinality before join','All Pinal-claim ACS and Pinal polygons included with match status','Join row count and unmatched/conflict audit','Geometry CRS/validity and CSV round-trip'],
 'next_action':'Create and execute analysis.py; inspect outputs and record measured validation results.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
