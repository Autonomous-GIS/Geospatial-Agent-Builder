import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); s=(w/'analysis.py').read_text()
print('old projection references',[(x,s.count(x)) for x in ['EPSG:26912','pinal_points','hospital_points']])
print('files',[(n,(w/n).exists(),(w/n).stat().st_size if (w/n).exists() else None) for n in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']])
print('script first lines','\n'.join(s.splitlines()[:18]))
print('result csv example','\n'.join((w/'results.csv').read_text().splitlines()[:3]))