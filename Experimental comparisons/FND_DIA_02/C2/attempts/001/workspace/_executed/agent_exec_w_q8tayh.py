import os,csv,json,re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=Path(os.environ['AGENT_DATA_DIR'])
for f in ['elevation_by_cover.csv','analysis_audit.md','skill_task_state.json']:
 q=w/f; print(f,q.exists(),q.stat().st_size if q.exists() else None)
print((w/'elevation_by_cover.csv').read_text())
a=(w/'analysis_audit.md').read_text()
print(a[:1800]); print('...tail...',a[-900:])
