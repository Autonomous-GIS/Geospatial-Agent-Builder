from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'decision_note.md'; s=p.read_text()
s=s.replace("Pima's source polygon is valid. Its UTM area is 0.013% below the supplied `CENSUSAREA` after square-mile conversion, a consistency check rather than an independent boundary validation.","Pima's source polygon is valid. UTM local linear scale factors across its extent are about 0.99963–1.00021; projected polygon area (23,791.219 km²) is 0.054% below the same boundary's ellipsoidal area (23,804.025 km²). It is also 0.013% below the supplied `CENSUSAREA` after square-mile conversion; neither comparison independently validates the boundary.")
p.write_text(s)
print('words',len(s.split()))
sp=w/'skill_task_state.json'; st=json.loads(sp.read_text()); st['verified_evidence'].update({'same_boundary_geodesic_area_km2':23804.025373310535,'utm_area_difference_from_geodesic_pct':-0.0538002091,'utm_linear_scale_factor_range_sampled': [0.9996327609,1.0002070338]}); st['completed_operations'].append('Checked UTM scale factors at county extent and compared planar polygon area with independent ellipsoidal area of the same boundary.')
sp.write_text(json.dumps(st,indent=2)+'\n')
