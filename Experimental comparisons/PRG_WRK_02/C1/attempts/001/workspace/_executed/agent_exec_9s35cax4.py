from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'terrain_cover_pipeline.py'
s=p.read_text().replace('    d,_,f = z[1:-1,:-2], z[1:-1,2:]\n','    d, f = z[1:-1,:-2], z[1:-1,2:]\n')
p.write_text(s)
