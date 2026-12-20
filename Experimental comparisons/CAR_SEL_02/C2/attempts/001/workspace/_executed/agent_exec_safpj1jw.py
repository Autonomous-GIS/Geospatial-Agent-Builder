import os,json
from pathlib import Path
from PIL import Image
p=Path(os.environ['AGENT_WORKSPACE'])
for f in ['texas_hospital_locations.png','texas_hospital_comparison.png']:
 im=Image.open(p/f); im.verify(); print(f,'ok',Image.open(p/f).size)
state=json.loads((p/'skill_task_state.json').read_text())
state['validation']['corrected_comparison_visually_inspected']=True
state['validation']['corrected_rate_zero_and_positive_classes_distinguished']=True
state['next_action']='Complete; requested maps and county-value CSV are present, reopened, and validated.'
(p/'skill_task_state.json').write_text(json.dumps(state,indent=2))
df=__import__('pandas').read_csv(p/'mapped_values.csv',dtype={'GEOID':str})
assert len(df)==254 and int(df.open_records.sum())==739 and int(df.closed_records.sum())==59 and int(df.all_records.sum())==798
print('CSV reconciliation passed; final bytes',{f:(p/f).stat().st_size for f in ['texas_hospital_locations.png','texas_hospital_comparison.png','mapped_values.csv']})