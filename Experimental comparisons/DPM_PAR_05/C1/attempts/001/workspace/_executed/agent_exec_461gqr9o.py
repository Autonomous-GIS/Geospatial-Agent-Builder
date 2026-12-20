import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); (w/'skill_task_state.json').write_text(json.dumps({
 'objective':'Create analysis-ready inventory of recorded OPEN hospitals in King County, Washington; quantify how repeated mapped locations and unknown bed decisions affect counts and recorded-capacity summaries while retaining source records.',
 'definitions':{'population':'hospital records where state=WA, county=King, status=OPEN (case-insensitive)','location grouping':'connected components by Euclidean distance after projecting WGS84 to UTM zone 10N; exact coordinate, 100 m, and 250 m sensitivities','unknown beds':'null remains unknown in source output; zero-fill is a clearly labeled sensitivity only'},
 'method':'Filter source records; validate county FIPS and coordinates against supplied King County polygon; keep one point feature per matching source row; attach alternative location-group IDs; report row and group summaries and unknown capacity separately.',
 'inputs':[{'path':'input/hospitals.csv','date':'not supplied','units':'beds field; coordinate fields latitude/longitude','provenance':'user-provided local source'}, {'path':'input/counties.geojson','date':'not supplied','units':'WGS84 geometry, GEOID','provenance':'user-provided local source'}],
 'verified_evidence':{'matched_rows':29,'king_fips':'53033','inside_county_polygon':29,'known_beds':25,'unknown_beds':4,'zero_beds':0,'known_bed_sum':5433,'exact_groups':29,'groups_100m':28,'groups_250m':27},
 'artifacts':['facilities.gpkg','audit.csv','decision_note.md','analysis.py'],
 'completed_operations':['Inspected source schemas and matching rows','Validated all matched coordinates covered by King County polygon','Measured projected pair distances and calculated group/capacity sensitivities'],
 'unresolved_assumptions':['Nearby points are candidate co-location, not proof of duplicate institutional identity; name field is retained as supplied and is not used as a deduplication key.','Beds field reference date and operational definition not supplied.'],
 'validation_gates':['Reconcile selected source rows to output feature count','Preserve missing beds as null','Confirm all coordinates in county polygon','Reconcile scenarios and audit counts'],
 'next_action':'Write reproducible analysis script and artifacts, run and validate.'
},indent=2))
print(w/'skill_task_state.json')