from pathlib import Path
import os,json,re
W=Path(os.environ['AGENT_WORKSPACE'])
p=W/'analysis.py'; s=p.read_text()
s=s.replace('The reported road length is the sum\nof unique exact normalized line geometries clipped to a deterministic county\npartition (sorted GEOID precedence for boundary-coincident line segments).', 'The reported road length is the sum\nof unique exact normalized line geometries clipped to county polygons. County\nlength totals are checked against an independent dissolved-region clip; this\ncheck detects duplicate positive-length segments on shared county boundaries.')
s=s.replace('# Partition adjoining counties. Any positive-length road exactly on a shared\n# boundary is attributed once, to the first (lowest) GEOID in sorted order.', '# Resolve any overlapping county polygon area by sorted GEOID precedence.\n# Closed polygon edges may still touch. The independent region-length check below\n# will detect duplicated positive-length road segments on shared boundaries.')
p.write_text(s)
n=W/'decision_note.md'; note=n.read_text()
note=note.replace('Segments lying exactly on shared county boundaries are assigned once, to the lowest GEOID. Length totals agree with an independently clipped Washington-wide result (difference 0 m); the county territory partition matches the dissolved county area (difference 0 m²).', 'The sum of county lengths agrees with an independently clipped Washington-wide result (difference 0 m), so no positive-length shared-boundary duplication affected this inventory; a mismatch would fail validation. The county territory partition matches the dissolved county area (difference 0 m²).')
n.write_text(note)
stp=W/'skill_task_state.json'; st=json.loads(stp.read_text())
st['definitions']['road_length']='Sum of metric length of unique exact normalized source line geometries clipped to county polygons; compare sum to dissolved-region clip to detect duplicated boundary segments.'
st['selected_method']='GeoPandas/Shapely; EPSG:5070. Retain source records for QA, collapse exact normalized geometries only for length, clip by spatial intersection to county polygons (resolve area overlap with GEOID order), independently clip to dissolved Washington region and validate sums, then compute indicators.'
st['unresolved_assumptions']=[x for x in st['unresolved_assumptions'] if 'exact shared-boundary lines assigned' not in x]
st['completed_operations']=[x.replace('deterministic county partition','county polygons') for x in st['completed_operations']]
stp.write_text(json.dumps(st,indent=2))
print('note words',len(re.findall(r"\b[\w'-]+\b",note)))