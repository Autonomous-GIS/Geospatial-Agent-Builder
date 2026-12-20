from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'_rerun_build.py'; s=p.read_text().replace('joined.geometry.equals(p.geometry)','all(a.equals(b) for a,b in zip(joined.geometry,p.geometry))').replace('re.geometry.equals(joined.geometry)','all(a.equals(b) for a,b in zip(re.geometry,joined.geometry))'); p.write_text(s); exec(compile(s,str(p),'exec'))