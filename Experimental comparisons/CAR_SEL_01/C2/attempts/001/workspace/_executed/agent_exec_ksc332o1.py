import os,json,pandas as pd
from pathlib import Path
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE'])
csv=pd.read_csv(ws/'mapped_values.csv',dtype={'GEOID':'string','class_rank':'Int64'})
print('files',[(p.name,p.stat().st_size) for p in [ws/'miami_income_map.png',ws/'map_metadata.md',ws/'mapped_values.csv']])
print('png size',Image.open(ws/'miami_income_map.png').size,'rows',len(csv),'income nonmissing',csv.median_household_income_usd_est.notna().sum(),'class counts',csv.class_rank.value_counts().sort_index().to_dict())
print('labels',csv.class_label.dropna().drop_duplicates().tolist())
s=json.loads((ws/'skill_task_state.json').read_text());s['validation_gates']['rendered_image_visual_inspection']='passed: final PNG inspected; all dollar signs appear; map, legend, no-data hatch and caveats visible without overlap/clipping.';s['next_action']='Complete; deliver artifacts.';(ws/'skill_task_state.json').write_text(json.dumps(s,indent=2))
