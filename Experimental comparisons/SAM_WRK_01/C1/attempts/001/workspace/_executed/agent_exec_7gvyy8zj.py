import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('col0, row0 = max(0, int(win.col_off)), max(0, int(win.row_off))\n            col1 = min(src.width, int(win.col_off + win.width))\n            row1 = min(src.height, int(win.row_off + win.height))','col0, row0 = max(0, int(win.col_off) - 1), max(0, int(win.row_off) - 1)\n            col1 = min(src.width, int(win.col_off + win.width) + 1)\n            row1 = min(src.height, int(win.row_off + win.height) + 1)')
open(p,'w').write(s)
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True,timeout=180); print(r.returncode,r.stdout,r.stderr[:1000])