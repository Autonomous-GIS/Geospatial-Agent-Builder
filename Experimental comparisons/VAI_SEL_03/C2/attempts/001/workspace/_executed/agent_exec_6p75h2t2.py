import os, pathlib, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
state={
  'objective':'Compare polygon centroids and interior representative points for Maricopa County, Arizona census tracts, test tract membership, and compare nearest recorded OPEN hospital distances.',
  'definitions':{'tracts':'Input tract polygons where STATEFP=04 and COUNTYFP=013 (Maricopa County); one output row per tract.','centroid':'Planar geometric centroid computed after projection to EPSG:26912; not population-weighted and not forced inside.','representative_point':'Shapely point-on-surface from projected tract geometry; one point per feature, not one per multipart component.','hospital_distance':'Straight-line Euclidean distance in EPSG:26912 to nearest hospital recorded OPEN in the provided hospital file and located in Arizona (AZ); all AZ counties included. This is not driving/access distance.'},
  'method':'Filter Maricopa tracts and Arizona OPEN hospitals. Reproject tract polygons and hospital coordinates to UTM zone 12N (EPSG:26912); compute projected centroid and point-on-surface, independently find nearest hospital by Euclidean point distance, then export point coordinates in EPSG:4326 and distances in km.',
  'inputs':[{'path':'tracts_az.gpkg','date':'not supplied','units':'geometry; EPSG:4326','provenance':'provided local input; layer tracts'}, {'path':'hospitals.csv','date':'not supplied','units':'latitude/longitude degrees; status text','provenance':'provided local input'}],
  'verified_evidence':{'tracts_total':1765,'Maricopa_tracts':1009,'tract_crs':'EPSG:4326','tract_geometries':'1765 Polygon; all valid, nonempty, nonmissing','hospitals_total':1703,'hospital_states':['TX','FL','PA','AZ','WA'],'OPEN_total':1604,'Arizona_hospital_records':144},
  'artifacts':['analysis.py','tract_location_check.csv','decision_note.md'],
  'completed_operations':['Inspected input schemas, CRS, feature counts, geometry status, and hospital status/state coverage.'],
  'unresolved_assumptions':['No dataset observation date is supplied. Arizona-wide OPEN hospitals are used rather than all states or Maricopa-only hospitals; this avoids comparing Maricopa tracts to an unrelated multi-state inventory while retaining nearby Arizona hospitals outside the county.','Euclidean distances are screening distances, not road-network travel distances.'],
  'validation_gates':['One row per Maricopa tract; retain stable GEOID; output points nonempty; point membership and CRS checked; verify nearest result against direct distances and validate IDs/attrs.'],
  'next_action':'Implement the analysis, run validations, summarize comparison and limitations.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(ws)