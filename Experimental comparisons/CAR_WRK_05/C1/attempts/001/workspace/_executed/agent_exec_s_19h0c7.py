from PIL import Image
from pathlib import Path
import os,numpy as np
p=Path(os.environ['AGENT_WORKSPACE'])/'landcover_context_map.png'; im=np.array(Image.open(p).convert('RGB'));print(im.shape)
# exact palette colors expected as 8-bit
for rgb in [(37,133,74),(215,48,39),(90,159,197),(214,201,142),(232,169,72),(104,184,165)]:
 ys,xs=np.where(np.all(im==rgb,axis=2));print(rgb,len(xs), ((xs.min(),xs.max(),ys.min(),ys.max()) if len(xs) else None))
