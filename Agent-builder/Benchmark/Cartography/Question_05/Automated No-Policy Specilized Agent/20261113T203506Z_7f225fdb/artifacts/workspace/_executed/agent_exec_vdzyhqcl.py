from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=max((w/'_executed').glob('agent_exec_qgd03ksc.py'),key=lambda p:p.stat().st_mtime)
s=p.read_text().replace("sg=sg.set_crs(2263)","sg=sg.set_crs(2263,allow_override=True)")
exec(compile(s,str(p),'exec'))