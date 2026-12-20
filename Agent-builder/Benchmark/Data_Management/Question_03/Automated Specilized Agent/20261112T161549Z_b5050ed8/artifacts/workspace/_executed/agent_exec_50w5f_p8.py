import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for f in ['quality_report.json','source_manifest.json','metadata.json','processing_run.json']:
 d=json.loads((W/f).read_text());print('\n',f); print(json.dumps(d,indent=2)[:5000])
