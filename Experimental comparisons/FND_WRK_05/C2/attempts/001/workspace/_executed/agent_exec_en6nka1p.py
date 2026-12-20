import json,os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence']=[
 {"observation":"Input schemas inspected: 1,703 hospital rows, 480,810 AZ road LineStrings (EPSG:4326), national county polygons (EPSG:4326), population table with 2024 denominator.","artifact":"provided inputs; schema/stat checks performed locally"},
 {"observation":"Target OPEN records by supplied FIPS: Maricopa 69 (55 with beds, 14 missing; known beds 9,705), Pinal 6 (3 with beds, 3 missing; 249), Pima 21 (16 with beds, 5 missing; 3,157). One Pima-FIPS OPEN point falls within Pinal polygon.","artifact":"results.csv; analysis.py spatial point audit"},
 {"observation":"County-clipped road lengths: Maricopa 51,731.7323 km, Pinal 19,156.2024 km, Pima 25,080.4796 km. The three-county clip sums to union-intersection length (95,968.414315 km), exact within computed precision.","artifact":"results.csv; analysis.py union conservation gate"},
 {"observation":"County population/area denominators present and positive; projected polygon area differs from supplied Census land area by <2%. Analysis script reran successfully; note is 347 words.","artifact":"results.csv; decision_note.md; analysis.py"}
]
s['completed_operations']=["Read and validated input schemas, coordinate systems, target county identifiers, status/bed completeness, population and land-area denominators.","Used FIPS-based OPEN hospital records; audited coordinates against county polygons and preserved reported county assignment with mismatch flag.","Clipped Arizona line geometries to target county polygons in EPSG:5070; measured lengths; checked union conservation.","Calculated parallel raw and normalized hospital/road indicators; wrote results.csv, decision_note.md (<400 words), analysis.py; independently reran script."]
s['unresolved_assumptions']=["Input inventory does not specify full data vintage or road/hospital inventory completeness; results describe supplied records only.","Beds may be missing and recorded capacity is not staffed/available beds or quality/access.","A point-in-polygon discrepancy for one OPEN hospital is retained under supplied FIPS and explicitly flagged.","Road centerline length does not establish network connectivity, traffic capacity, travel reliability, or accessibility."]
s['next_action']='Deliver the three requested artifacts; descriptive conclusions only, with material inventory and service-capacity limitations stated.'
p.write_text(json.dumps(s,indent=2))
# final validation list and note words, CSV dimensions
import pandas as pd
print('artifacts',[(x,(W/x).stat().st_size) for x in ['results.csv','decision_note.md','analysis.py']])
print('rows/cols',pd.read_csv(W/'results.csv',dtype={'county_fips':str}).shape,'fips',pd.read_csv(W/'results.csv',dtype={'county_fips':str}).county_fips.tolist())
print('note_words',len((W/'decision_note.md').read_text().split()))