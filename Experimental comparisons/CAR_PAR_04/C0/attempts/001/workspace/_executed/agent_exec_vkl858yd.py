import os,pathlib,subprocess
p=pathlib.Path(os.environ['AGENT_WORKSPACE']+'/analysis.py'); s=p.read_text()
s=s.replace('zx0,zx1=-113500,-78000\nzy0,zy1=3500000,3618000','zx0,zx1=480000,530000\nzy0,zy1=3550000,3600000')
s=s.replace('legax.text(0,1.0,"CAPACITY SYMBOLS",fontsize=9,weight="bold",color="#263d49",va="top")','legax.text(0,1.0,"CAPACITY SYMBOLS",fontsize=9,weight="bold",color="#263d49",va="top",transform=legax.transAxes)')
p.write_text(s)
r=subprocess.run(['python',str(p)],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[-500:])
from PIL import Image
im=Image.open(os.environ['AGENT_WORKSPACE']+'/map.png');print('image',im.size)