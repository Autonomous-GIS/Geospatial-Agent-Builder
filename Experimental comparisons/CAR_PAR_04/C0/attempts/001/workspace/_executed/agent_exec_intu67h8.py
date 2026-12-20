import os, runpy, matplotlib.pyplot as plt, numpy as np
# Rather than rerun script save diagnostics via modify copy to stop before save? use source insert diagnostics before savefig
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; s=open(p).read().replace('fig.savefig(OUT/"map.png",dpi=220,facecolor=fig.get_facecolor(),bbox_inches="tight")', '''fig.canvas.draw()
print("FIGSIZE",fig.get_size_inches())
for ai,a in enumerate(fig.axes):
 print("AX",ai,"pos",a.get_position().bounds,"lim",a.get_xlim(),a.get_ylim())
for t in fig.findobj(match=plt.Text):
 bb=t.get_window_extent(renderer=fig.canvas.get_renderer()).transformed(fig.transFigure.inverted())
 if (bb.x0 < -.01 or bb.y0 < -.01 or bb.x1 > 1.01 or bb.y1 > 1.01): print("OUTTEXT",repr(t.get_text()),bb.bounds)
fig.savefig(OUT/"map.png",dpi=220,facecolor=fig.get_facecolor(),bbox_inches="tight")''')
open('/tmp/debugmap.py','w').write(s)
import subprocess
r=subprocess.run(['python','/tmp/debugmap.py'],capture_output=True,text=True,env=os.environ); print(r.stdout[:5000]); print(r.stderr[-500:])