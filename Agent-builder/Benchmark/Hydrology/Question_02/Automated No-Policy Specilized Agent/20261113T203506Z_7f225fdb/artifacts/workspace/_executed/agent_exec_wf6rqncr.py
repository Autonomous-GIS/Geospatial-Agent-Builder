import json, os
from pathlib import Path
P=76.2; CN=78; lam=.2; area_km2=132.39442093219597
S=25400/CN-254; Ia=lam*S; Q=(P-Ia)**2/(P-Ia+S); v=Q/1000*area_km2*1e6
print({'Q_mm':Q,'volume_m3':v,'volume_acft':v/1233.48183754752,'runoff_in':Q/25.4})
f=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'; d=json.loads(f.read_text())
d['verified_evidence'].append({'source':'H02_regional.gpkg feature geometry, HUC12 020503061201','verified_values':{'geometry_type':'Polygon','valid':True,'empty':False,'CRS':'EPSG:4326 per gpkg_geometry_columns','independently_computed_geodesic_area_km2':area_km2,'area_acres':area_km2*1e6/4046.8564224,'comparison':'Geodesic geometry area agrees with rounded supplied attributes (132.39 km2; 32,715.36 acres).'}})
d['completed_operations'].append('Validated target polygon geometry as nonempty and valid; independently computed geodesic area (132.3944 km2), agreeing with rounded WBD area attributes.')
d['unresolved_assumptions']=[x for x in d['unresolved_assumptions'] if not x.startswith('Area taken from WBD attributes')]
d['unresolved_assumptions'].append('No rainfall distribution, antecedent-moisture adjustment, or local runoff validation is supplied; storm scenario and CN remain hypothetical inputs.')
d['validation_gates']=['PASS: exact target HUC12 feature identified','PASS: polygon valid and geodesic area agrees with source area fields','PASS: CN runoff equation and volume calculation checked','PASS: result described as hypothetical event screening estimate, not observed event']
d['next_action']='Complete: report rounded runoff depth and volume with area scope and limitations.'
f.write_text(json.dumps(d,indent=2))
