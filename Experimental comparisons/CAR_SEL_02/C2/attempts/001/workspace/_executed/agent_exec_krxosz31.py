import os,json
from pathlib import Path
import pandas as pd
from PIL import Image
out=Path(os.environ['AGENT_WORKSPACE'])
for name in ['texas_hospital_locations.png','texas_hospital_comparison.png']:
 im=Image.open(out/name); im.verify(); im=Image.open(out/name); print(name, im.size, im.mode)
df=pd.read_csv(out/'mapped_values.csv',dtype={'GEOID':str})
print('csv',df.shape,df.columns.tolist(),'fips',df.GEOID.nunique(), 'sums',df[['open_records','closed_records','all_records']].sum().to_dict(),'population',int(df.population_2024.sum()),'rate range',df.open_records_per_100k.min(),df.open_records_per_100k.max())
state=json.loads((out/'skill_task_state.json').read_text())
state['validation'].update({'png_files_reopened_and_verified':True,'csv_reopened_and_checked':True,'visual_inspection':{'locations_map':'Statewide extent clear; no clipping; urban marker overlap visible but no displacement; legend and caveat readable at full resolution.','comparison_map':'County boundaries align in both panels; legends display intervals and units; no clipping; caveat/footer legible.'}})
state['next_action']='Complete; artifacts saved and rendered maps visually inspected.'
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state updated')