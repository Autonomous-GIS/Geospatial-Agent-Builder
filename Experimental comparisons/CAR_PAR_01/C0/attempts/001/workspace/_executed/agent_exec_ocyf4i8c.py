import os
from PIL import Image
w=os.environ['AGENT_WORKSPACE']
for name in ['pima_terrain_map.png','parameter_comparison.png','cartography_notes.md']:
 p=os.path.join(w,name)
 print(name,os.path.getsize(p), (Image.open(p).size if name.endswith('.png') else 'markdown'))
