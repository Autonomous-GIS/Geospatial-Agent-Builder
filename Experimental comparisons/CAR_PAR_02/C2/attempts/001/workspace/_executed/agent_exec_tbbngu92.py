import os,json
from pathlib import Path
from PIL import Image
import pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
st=json.loads((w/'skill_task_state.json').read_text())
st['validation_gates']['independent_recalculation']='passed: recomputed each site value from raw input (POC means, then equal-weight channel mean); CSV four-decimal rounding differs by <0.00005 µg/m³ at all sites'
st['validation_gates']['saved_png_visual_inspection']='passed: visually inspected final saved PNG after top-padding revision; map upright, title/subtitle and legend/caption readable'
st['validation_gates']['artifact_consistency']='passed: 22 CSV rows, 7,711 retained observations, 23 POC channels, site values 3.9302–8.3127 µg/m³; methods matches run and projected display EPSG:3857'
st['next_action']='Complete; all requested artifacts delivered. Coordinate datum, source QA/version and sample-duration code semantics remain documented limitations.'
(w/'skill_task_state.json').write_text(json.dumps(st,indent=2))
im=Image.open(w/'wa_monitor_map.png')
print({'png_dimensions':im.size,'png_format':im.format,'deliverables':{x:(w/x).exists() for x in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md']},'task_state_updated':True})