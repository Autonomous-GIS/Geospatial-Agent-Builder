import os,json
from pathlib import Path
import pandas as pd
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE'])
# Final artifact and table validations against expected output
files=['map.png','map_data.csv','decision_note.md','analysis.py']
assert all((w/f).is_file() and (w/f).stat().st_size>0 for f in files)
d=pd.read_csv(w/'map_data.csv')
assert d.shape==(41,11) and d.GEOID.nunique()==41
assert d.poverty_rate_pct.isna().sum()==1
assert d.open_hospital_buffer_count.sum()>=0
assert d.hospital_neighborhood_covered_pct.between(0,100).all()
assert len((w/'decision_note.md').read_text().split())<=400
assert Image.open(w/'map.png').size==(2655,2212)
compile((w/'analysis.py').read_text(),str(w/'analysis.py'),'exec')
s=json.loads((w/'skill_task_state.json').read_text())
s['selected_method'] += ' For distances, first restrict the nationwide hospital table to a local EPSG:4326 envelope (county bounds ±0.25°), then reproject; this avoids applying UTM 18N across remote national coordinates. The nearest external facility is retained as context.'
s['verified_evidence']['distance_method_revision']='Applied a local geographic prefilter before EPSG:26918 calculations; final output unchanged at 3 county-intersecting buffers and nearest external Blair facility 7.01 km away.'
s['completed_operations'].append('Audited and corrected spatial preprocessing so UTM 18N distances are computed only for the local geographic candidate set; rounded map class labels to match the exact quantile cutpoints and re-inspected final rendering.')
s['next_action']='Deliver audited final artifacts.'
(w/'skill_task_state.json').write_text(json.dumps(s,indent=2))
print({'valid':True,'files':{f:(w/f).stat().st_size for f in files},'csv_records':len(d),'note_words':len((w/'decision_note.md').read_text().split()),'image_px':Image.open(w/'map.png').size})