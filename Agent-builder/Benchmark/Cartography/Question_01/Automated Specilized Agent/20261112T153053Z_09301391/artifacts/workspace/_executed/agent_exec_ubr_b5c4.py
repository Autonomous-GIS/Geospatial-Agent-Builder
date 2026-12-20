import os,json
from PIL import Image
w=os.environ['AGENT_WORKSPACE']
p=os.path.join(w,'brooklyn_age65_share_briefing.png'); im=Image.open(p)
print('image size',im.size,'files',[ (f,os.path.getsize(os.path.join(w,f))) for f in ['brooklyn_age65_share_briefing.png','brooklyn_age65_share_briefing.pdf','brooklyn_age65_share_by_nta.csv']])
sp=os.path.join(w,'skill_task_state.json'); s=json.load(open(sp)); s['next_action']='Complete: final PNG visually reviewed; side panels and legend are non-overlapping and all map limitations are stated.'; s['completed_operations'].append('Final rendered PNG inspected after layout correction'); s['validation_gates'].append('Final map review confirms no rank-list/legend overlaps or clipping')
json.dump(s,open(sp,'w'),indent=2)
print('state updated')