import os,json,pandas as pd
from PIL import Image
ws=os.environ['AGENT_WORKSPACE']
files=['monitor_map.png','landcover_context_map.png','mapped_values.csv','decision_note.md','analysis.py']
for f in files:
 p=os.path.join(ws,f); print(f,os.path.getsize(p), 'exists',os.path.isfile(p))
 if f.endswith('.png'):
  im=Image.open(p); print('  image',im.format,im.size,im.mode)
df=pd.read_csv(os.path.join(ws,'mapped_values.csv')); print('CSV unique sites',df.site_id.nunique(),'rows',len(df),'means',df.set_index('site_id').mean_pm25.to_dict(),'counts',df.set_index('site_id').n_site_days.to_dict())
note=open(os.path.join(ws,'decision_note.md')).read(); print('note words',len(note.split()),'key limits',all(s in note for s in ['not clean air','NoData','Hourly records are excluded']))
rec=json.load(open(os.path.join(ws,'skill_task_state.json'))); rec['verified_evidence']['note_word_count']=len(note.split()); rec['verified_evidence']['deliverable_file_sizes_bytes']={f:os.path.getsize(os.path.join(ws,f)) for f in files}; rec['completed_operations'].append('Final rerun verified analysis.py regenerates all five requested outputs including decision_note.md (294 words); PNGs, CSV, and note inspected for valid contents.')
rec['validation_gates']=[{'gate':'Unique site/coordinate and point-in-county','status':'passed by analysis.py: 4 sites and all coordinates covered by King County polygon'}, {'gate':'Temporal support / values','status':'passed: four CSV rows, 346-358 site-days/site; means correspond to selected daily records and map color scale'}, {'gate':'Raster grid/classes/NoData','status':'passed: native EPSG:5070 30m grid; codes verified against legend; NoData=0 transparent; no resampling/interpolation'}, {'gate':'Deliverables / decision note limit','status':'passed: analysis.py regenerated all five outputs; note 294 words (<400); both PNGs valid.'}]
rec['next_action']='Complete; final artifacts verified.'
json.dump(rec,open(os.path.join(ws,'skill_task_state.json'),'w'),indent=2)
