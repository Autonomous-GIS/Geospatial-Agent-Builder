import os,pathlib,json,pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note

Mapped the 21 records in `hospitals.csv` with `state=AZ`, `county=Pima`, and `status=OPEN`; the supplied county boundary is `GEOID 04019` in `counties.geojson`. Each record remains a separate point, located at its supplied longitude/latitude. Positive recorded `beds` values use circles whose display area is directly proportional to beds (`Matplotlib s = 720 × beds / 541 pt²`); the legend uses that same scale. Null capacity is an orange X and recorded zero is a hollow diamond, never conflated with null. The selected data contain 16 positive values (16–541 beds), 5 unknowns, and **no recorded zeros**; the zero symbol is included in the legend to make the distinction explicit, not to imply an observed zero.

The Tucson inset enlarges the dense cluster without moving points. Symbols represent reported locations and capacity totals, not individual patients or within-county distribution; overlap in the Tucson cluster can obscure coincident/nearby records. One record attributed to Pima plots approximately 606 m outside the supplied county polygon; it is retained at its original coordinates and flagged on the map. This likely reflects source-location/boundary disagreement, not grounds to silently discard or relocate it.

The input extract date and bed-field reference date/definition are not supplied. `OPEN`, locations, and bed values are therefore shown as recorded, not independently verified or interpreted as current available/ staffed beds. Input source attribution is retained per record in `map_data.csv`.
'''
(ws/'decision_note.md').write_text(note)
# validation summary, outputs, direct checks
x=pd.read_csv(ws/'map_data.csv')
print('word_count',len(note.split()),'csv rows',len(x),'capacity statuses',x.capacity_status.value_counts().to_dict())
from PIL import Image
im=Image.open(ws/'map.png'); im.verify(); print('image',im.format,im.size,'files',[(p.name,p.stat().st_size) for p in [ws/'map.png',ws/'map_data.csv',ws/'analysis.py',ws/'decision_note.md']])
# update task state
state=json.loads((ws/'skill_task_state.json').read_text())
state['completed_operations']=["Filtered exact Pima/AZ/OPEN records without aggregation; exported all selected source fields plus capacity_status to CSV.","Projected county and point layers from declared CRS84 to EPSG:26912; confirmed 20/21 points intersect boundary and retained one county-attributed point 605.6 m outside.","Rendered county overview and Tucson inset with proportional positive-bed circles and separate missing/zero symbols; manually inspected exported PNG.","Verified unique 21 record IDs; 16 positive, 5 null, 0 recorded zero; maximum capacity 541; proportional area ratio test and output reopen checks passed."]
state['verified_evidence'].update({'positive_beds':16,'points_inside_boundary':20,'points_outside_boundary':1,'max_outside_boundary_m':605.6,'marker_area_factor_pt2_per_bed':720/541,'artifacts':['map.png','map_data.csv','decision_note.md','analysis.py']})
state['unresolved_assumptions'] += ["One supplied Pima coordinate is approximately 606 m outside the boundary geometry; retained at the source coordinate.","Tucson point overlap remains; locations are not jittered, so some marks may obscure others."]
state['next_action']='Deliver the four requested artifacts; no critical processing validation remains.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
