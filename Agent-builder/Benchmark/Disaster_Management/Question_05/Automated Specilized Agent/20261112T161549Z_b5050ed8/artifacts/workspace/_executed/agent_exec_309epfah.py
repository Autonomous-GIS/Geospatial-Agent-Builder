import json, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Determine whether supplied effective flood-hazard map can establish which properties actually flooded during Hurricane Ida (2021), and provide a supported geographic assessment.',
 'definitions':{'effective flood-hazard map':'mapped regulatory/special flood hazard zone layer, not event-observed inundation unless metadata says otherwise','actual flooding':'observed property-level inundation/damage during Ida, with event date and property identity'},
 'selected_method':'Inspect supplied GeoPackages, layer schema/CRS/extent/categories and spatial support; assess whether the supplied evidence includes event-specific observations and property geometries/identifiers. Use geographic overlay summary only where valid, explicitly as screening rather than actual impact.',
 'required_inputs':[
  {'name':'D02_regional.gpkg','date':'unknown from file','units':'polygon zones','provenance':'provided source file; layer D02_regional; EPSG:4326','status':'inspected schema, extent, sample attributes'},
  {'name':'lancaster_2020_population_tracts.gpkg','date':'2020 population geography','units':'census tract polygons and population count','provenance':'provided source file; layer lancaster_2020_population_tracts; EPSG:4269','status':'inspected schema, extent, sample attributes'}],
 'verified_evidence':[], 'completed_operations':['Inventoried two supplied GeoPackages and inspected layers, schemas, CRS, extents, and sample attributes.'],
 'unresolved_assumptions':['Date/effective version and source metadata for D02 are not encoded in inspected attributes.','No parcel/property inventory or observed Ida flood/damage data supplied.'],
 'validation_gates':['Confirm mapped categories and spatial coverage.','Do not infer actual flooding from regulatory hazard zones.','Support geographic scope and any spatial summary with robust calculations.'],
 'next_action':'Summarize zone classes and geographic coverage, check intersections with supplied census tracts and distinguish hazard screening from event impact.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('saved task record',ws/'skill_task_state.json')