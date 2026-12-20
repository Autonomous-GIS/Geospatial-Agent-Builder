import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=w/'decision_note.md';s=p.read_text()
s=s.replace('King has more mapped centerline per land area (441.6 vs 270.2 km per 100 km²)','King has more mapped centerline per land area (436.5 vs 268.8 km per 100 km²)')
s=s.replace('Pierce has more mapped road (12.41 vs 10.34 km)','Pierce has more mapped road (12.35 vs 10.22 km)')
s=s.replace('Road length is the sum of mapped centerlines clipped to county boundaries, with no facility/access or road-class weighting; it is not a measure of connectivity, condition, or travel.','Road length is the sum of unique normalized centerline geometries clipped to county boundaries; exact duplicate geometries are removed globally to avoid counting duplicated mapped linework twice. There is no facility/access or road-class weighting, and length is not a measure of connectivity, condition, or travel.')
p.write_text(s)
# update skill record
sp=w/'skill_task_state.json';st=json.loads(sp.read_text());st['definitions']['mapped_road_provision']='Sum of unique normalized mapped road centerline geometries physically intersecting each county boundary, projected and clipped; report km per 1,000 county residents (2024) and km per 100 km² Census land area.'
st['method']='Deduplicate exact normalized road geometries globally, clip road linework to King/Pierce county polygons in EPSG:5070; use supplied Census CENSUSAREA land area and population rates. Compute WGS84 geodesic distances from tract representative points to every valid-coordinate OPEN hospital nationally; summarize by county. All nearest records for the 688 target tracts were WA records. Descriptive only; no causal inference or statistical tests with two counties.'
st['verified_evidence']['clipped_road_km']={'King':23914.733186,'Pierce':11622.280710}
st['verified_evidence']['road_km_per_1000_2024']={'King':10.219050,'Pierce':12.348758}
st['verified_evidence']['road_km_per_100_km2']={'King':436.456726,'Pierce':268.785035}
st['verified_evidence']['road_source_rows_dedup']={'source_rows':374761,'normalized_duplicate_geometries_removed':11478,'unique_geometry_rows':363283}
st['completed_operations'][1]='Deduplicated 11,478 identical normalized line geometries from the 374,761-row road input, clipped unique road geometries to county boundaries, and calculated total length, per-capita length and Census land-area density.'
st['validation_gates_status']['road duplicate and clipping treatment']='passed; 11,478 exact normalized geometries removed globally; each county clipped length was below the candidate unique-geometry length.'
sp.write_text(json.dumps(st,indent=2))
print('note words',len(s.split())); print(s[:1000])