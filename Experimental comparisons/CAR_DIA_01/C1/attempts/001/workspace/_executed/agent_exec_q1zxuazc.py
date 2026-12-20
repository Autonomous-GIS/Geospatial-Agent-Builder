from PIL import Image
import os
w=os.environ['AGENT_WORKSPACE']
for fn in ['dfw_hospitals_map.png','map_comparison.png']:
 im=Image.open(os.path.join(w,fn)); print(fn,im.size,im.mode,im.format)
print('audit bytes',os.path.getsize(os.path.join(w,'map_audit.md')))
