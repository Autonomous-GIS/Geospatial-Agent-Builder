import os,subprocess,sys
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('from rasterio.windows import Window, window_transform','from rasterio.windows import Window').replace('window_transform(win, src.transform)','src.window_transform(win)')
open(p,'w').write(s)
r=subprocess.run([sys.executable,p],capture_output=True,text=True)
print('exit',r.returncode,'out',r.stdout,'err',r.stderr[:2000])