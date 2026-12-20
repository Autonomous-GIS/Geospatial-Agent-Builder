from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'workflow.md'; s=p.read_text(); s=s.replace('27–408 tracts per county','2–408 tracts per county'); p.write_text(s)
