from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'_executed/agent_exec_ny671pjh.py'
s=p.read_text(); s=s.replace('joined.geometry.equals(p.geometry).all()','joined.geometry.equals(p.geometry)')
s=s.replace('re.geometry.equals(joined.geometry).all()','re.geometry.equals(joined.geometry)')
t=w/'_rerun_build.py'; t.write_text(s); exec(compile(s,str(t),'exec'))