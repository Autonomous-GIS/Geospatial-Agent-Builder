import json, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
state={
 'objective':'Compare estimated flood exposure under the supplied reconstructed flood footprint and alternative sensitivity boundary in Lancaster, Pennsylvania.',
 'definitions':{'primary_estimate':'2020 tract population allocated proportionally by tract polygon area intersecting each footprint (uniform within-tract distribution screening proxy).','alternative':'Same calculation using ida_boundary_sensitivity polygon.','support':'Flood polygon/boundary geometry; 2020 census tract population; school locations are available for supplemental point exposure.'},
 'selected_method':'Project geometries to a local metric CRS, dissolve footprint features to avoid duplicate area, intersect each zone with tracts, estimate tract population by area fraction, and compare counts and overlap; count schools by point intersection.',
 'required_inputs':[{'path':'data/ida_2021_lancaster_footprint.gpkg','date':'2021 (filename label)','units':'polygon, EPSG:4326','provenance':'user-supplied project data; metadata not yet independently verified'},{'path':'data/ida_boundary_sensitivity.gpkg','date':'not stated','units':'polygon, EPSG:4326','provenance':'user-supplied project data'},{'path':'data/lancaster_2020_population_tracts.gpkg','date':'2020','units':'tract total population P1_001N','provenance':'user-supplied project data; population distribution within tracts unknown'},{'path':'data/schools_lancaster_2021.gpkg','date':'2020-2021 school year','units':'point locations','provenance':'user-supplied project data'}],
 'verified_evidence':[], 'completed_operations':['Inventoried input layers, schemas, CRS, feature counts and extents.'],
 'unresolved_assumptions':['Uniform population within each tract for areal allocation; alternative boundary construction/meaning and source lineage not documented in supplied files.','Whether user intends population exposure only or also critical facilities; school point inventory may be supplemental.'],
 'validation_gates':['Check geometry validity, overlap/dissolve semantics, CRS and intersection area totals, tract population conservation bounds, and sensitivity zone overlap.'],
 'next_action':'Compute population and school exposure for both polygons, compare absolute/relative change, and save reproducible outputs.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(ws/'skill_task_state.json')