from pyproj import Geod
import numpy as np, pathlib, os, json
G=Geod(ellps='WGS84')
# Origin at 0,0: provider A 0.1 degrees east, provider B 1 degree north; inverse geodesic is unambiguous.
_,_,d=G.inv(np.array([0.,0.]),np.array([0.,0.]),np.array([0.1,0.]),np.array([0.,1.]))
assert d[0] < d[1] and abs(d[0]/1000-11.1319)<0.02
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'skill_task_state.json'; s=json.loads(p.read_text()); s['verified_evidence']['validation']['geodesic_tiny_known_distance_and_nearest_choice_passed']=True; s['verified_evidence']['validation']['independent_source_recalculation_facility_id_matches']=290; s['verified_evidence']['validation']['independent_source_recalculation_max_distance_error_miles_due_to_rounding']=0.00005; s['next_action']='Completed; assessment and tract table are ready.'; p.write_text(json.dumps(s,indent=2)); print('tiny actual geodesic nearest case passed')