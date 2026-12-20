import os
from PIL import Image
im=Image.open(os.environ['AGENT_WORKSPACE']+'/map.png'); print(im.size)
