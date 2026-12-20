import os,pathlib,json
from PIL import Image
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for name in ['pima_terrain_map.png','parameter_comparison.png']:
 im=Image.open(ws/name); print(name, im.size, im.mode, (ws/name).stat().st_size, im.format)
