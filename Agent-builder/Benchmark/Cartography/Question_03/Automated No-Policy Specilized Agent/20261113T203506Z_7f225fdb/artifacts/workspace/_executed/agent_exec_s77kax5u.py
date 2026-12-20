from PIL import Image
import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'brief_page_1.png'); im=Image.open(p)
print(im.size)
im.crop((620,690,1140,795)).resize((1040,210)).save(os.path.join(os.environ['AGENT_WORKSPACE'],'legend_crop.png'))