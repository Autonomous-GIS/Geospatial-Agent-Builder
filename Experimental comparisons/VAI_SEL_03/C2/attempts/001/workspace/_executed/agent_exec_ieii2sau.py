import os,json,pathlib,pandas as pd,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(ws/'tract_location_check.csv',dtype={'GEOID':'string','centroid_nearest_hospital_id':'string','representative_nearest_hospital_id':'string'})
delta=d.distance_difference_rep_minus_centroid_km
note='''# Tract point and hospital-distance comparison

Analyzed **1,009 Maricopa County tracts** (STATEFP 04, COUNTYFP 013). Centroids and Shapely point-on-surface representative points were computed from the tract polygons in NAD83 / UTM zone 12N (EPSG:26912); output point coordinates are longitude/latitude (EPSG:4326). Centroids are planar geometric centers, not population centers. Representative points are guaranteed in-feature locations, not population or label anchors.

For each location, the nearest hospital was selected from the **135 valid-coordinate records marked OPEN in Arizona**, including Arizona counties beyond Maricopa. The supplied inventory spans multiple states, so it was not treated as a national competitor set. Distances are projected straight-line kilometres, not road-network distance, travel time, or an access measure. No inventory date was supplied; OPEN is the recorded status, not an independently verified current status.

**Containment:** all 1,009 representative points are strictly inside their tracts. 1,008 centroids are strictly inside; the remaining centroid (tract GEOID 04013816502) is outside and is not covered by its tract. This is why centroid should not be used when point-in-tract is required.

**Distance comparison:** median centroid-to-nearest-hospital distance is 3.479 km; median representative-point distance is 3.452 km. The median signed change (representative minus centroid) is effectively zero (+0.00003 km); median absolute change is 0.020 km. Changes range from −3.820 to +5.861 km, and the nearest hospital record differs between methods for 18 tracts. Thus the overall median is similar, but feature-level differences can be material, especially for outlying tracts.

Use the representative point for an in-tract geometric anchor. Neither method establishes where residents live or how they reach care; population-weighted origins and network travel analysis are needed for access conclusions. See `tract_location_check.csv` for coordinates, containment flags, facility IDs/names/counties, both distances, and signed differences. Reproduce with `analysis.py` (input paths from AGENT_DATA_DIR; outputs to AGENT_WORKSPACE).
'''
(ws/'decision_note.md').write_text(note)
# update task state
sp=ws/'skill_task_state.json'; state=json.loads(sp.read_text())
state['verified_evidence'].update({
  'Arizona_OPEN_hospitals_with_valid_coordinates_used':135,
  'Maricopa_tracts_analyzed':1009,
  'centroid_strictly_inside':int(d.centroid_within_tract.sum()),
  'centroid_covered_including_boundary':int(d.centroid_covered_by_tract.sum()),
  'representative_strictly_inside':int(d.representative_within_tract.sum()),
  'representative_covered':int(d.representative_covered_by_tract.sum()),
  'median_centroid_nearest_distance_km':float(d.centroid_nearest_distance_km.median()),
  'median_representative_nearest_distance_km':float(d.representative_nearest_distance_km.median()),
  'median_signed_distance_delta_km':float(delta.median()),
  'median_absolute_distance_delta_km':float(delta.abs().median()),
  'distance_delta_range_km':[float(delta.min()),float(delta.max())],
  'nearest_hospital_record_changed_count':int((d.centroid_nearest_hospital_id!=d.representative_nearest_hospital_id).sum()),
  'output_rows_columns':[int(d.shape[0]),int(d.shape[1])],
  'centroid_outside_GEOID':d.loc[~d.centroid_within_tract,'GEOID'].tolist()
})
state['completed_operations'] += ['Created and executed analysis.py; computed projected centroid/point-on-surface locations, strict and boundary-inclusive membership, and independently nearest Arizona OPEN hospital distances.','Validated output cardinality and ordered unique GEOIDs, point outputs, representative containment, finite distances, and selected distances against direct geometry distance; summarized results in decision_note.md.']
state['unresolved_assumptions']=['Hospital status and inventory date are as supplied and not independently verified.','Euclidean distances are screening distances, not road-network travel distances.','Neither geometric point is population-weighted; residential locations were not provided.']
state['validation_gates']=['Passed: 1,009 output rows and unique stable GEOIDs match filtered source order.','Passed: all source Maricopa tract polygons valid and polygonal; no repairs/exclusions.','Passed: all point outputs nonempty; representative points are strictly within their polygons (1,009/1,009); 1,008/1,009 centroids strictly within (one exterior).','Passed: output geometry coordinates labeled in EPSG:4326; computation and distance units EPSG:26912 metres converted to km.','Passed: hospital distance nearest selections checked against direct geometry distances; CSV fields and finite distances checked.','Not validated: current hospital operational status or network accessibility; no network/population evidence was supplied.']
state['next_action']='Deliver the three generated artifacts; interpret distances as geometric screening comparisons only.'
sp.write_text(json.dumps(state,indent=2))
print('note words',len(note.split()),'outputs',[(f,(ws/f).stat().st_size) for f in ['tract_location_check.csv','decision_note.md','analysis.py','skill_task_state.json']])