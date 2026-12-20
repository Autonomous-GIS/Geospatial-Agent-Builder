import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read().replace('bottom = top + transform.d * raw.shape[0] + transform.e * raw.shape[1]','bottom = top + transform.d * raw.shape[1] + transform.e * raw.shape[0]')
s=s.replace("ax.legend(handles=legend, loc='lower left'", "ax.legend(handles=legend, loc='upper left'")
open(p,'w').write(s)
import runpy
runpy.run_path(p,run_name='__main__')