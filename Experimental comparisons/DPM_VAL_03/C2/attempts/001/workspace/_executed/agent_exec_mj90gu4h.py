from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    for col in scols:\n        if col=="geometry": continue\n        if col not in out_i.columns:''','''    for col in scols:\n        # The stable key is compared separately by exact key-set validation.\n        if col in ("geometry", "hospital_id"): continue\n        if col not in out_i.columns:''')
p.write_text(s)
print('updated')