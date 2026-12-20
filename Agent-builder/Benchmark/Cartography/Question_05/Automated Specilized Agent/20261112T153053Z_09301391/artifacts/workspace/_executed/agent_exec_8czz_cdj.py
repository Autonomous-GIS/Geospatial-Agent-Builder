import os,json
from pathlib import Path
from datetime import datetime,timezone
W=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Assess supplied unverified draft and produce a defensible map of neighborhood park-property coverage for Brooklyn, Queens, and the Bronx.',
 'definitions':{'unit':'2020 Neighborhood Tabulation Area (NTA), as identified by nta2020/ntaname; not necessarily vernacular neighborhood','mapped_measure':'park_property_m2 / total mapped NTA polygon area, expressed as percent; intensive coverage share, not raw area, park access, or per-capita provision','population':'201 NTAs in supplied dataset: Brooklyn, Queens, Bronx','time_support':'NTA geography labeled 2020; observation date/period for park-property layer not supplied'},
 'selected_method':'Map the source park_property_fraction as a choropleth using a common, ordered sequential scale and the same explicit percentage breaks across all three boroughs. Retain native NTA geometry; use area-proportion rather than draft raw park area because the request is neighborhood coverage.',
 'required_inputs':[{'path':'data/park_property_area_nta.gpkg','layer':'park_property_area_nta','units':'park_property_m2 in m²; park_property_fraction 0–1','provenance':'Supplied source file. Embedded note says area is property area, not independently confirmed accessible park space; full upstream source/observation date not documented.'},{'path':'data/park_space_draft_map.gpkg','layer':'park_space_draft_map','units':'mapped_park_area (m²)','provenance':'Supplied draft map layer.'},{'path':'data/brooklyn_park_space_draft.png','provenance':'Supplied unverified visual draft.'}],
 'verified_evidence':[], 'completed_operations':['Inspected draft pixels and source layer fields/metadata.'],
 'unresolved_assumptions':['Whether mapped park property is publicly accessible, usable, or actual parkland is unverified.','Upstream source and reference date of park-property geometry/attributes are absent.','Denominator is total NTA polygon area; no evidence that it is land-only.'],
 'validation_gates':['Verify all three boroughs and NTA coverage, unique keys, missing/negative values.','Reconcile source and draft value joins; check fraction denominator against geometry area.','Check classification breaks/counts, valid geometries, output CRS/extent and inspect rendered artifact.'],
 'next_action':'Quantitatively validate data and build a map plus reproducible mapped data artifact.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(W/'skill_task_state.json')