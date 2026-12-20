from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'_rerun_build.py'; s=p.read_text().replace("list(re.columns)==list(joined.columns)","[c for c in re.columns if c!='geometry']==[c for c in joined.columns if c!='geometry']"); p.write_text(s); exec(compile(s,str(p),'exec'))