from PIL import Image
import os,numpy as np
from pathlib import Path
im=np.array(Image.open(Path(os.environ['AGENT_WORKSPACE'])/'landcover_context_map.png').convert('RGB'))
for y,x in [(670,710),(670,720),(670,700),(680,720),(650,710),(700,700)]:
 a=im[y-10:y+10,x-10:x+10]; u,c=np.unique(a.reshape(-1,3),axis=0,return_counts=True);print((x,y),sorted(zip(c.tolist(),[tuple(z) for z in u]),reverse=True)[:3])
