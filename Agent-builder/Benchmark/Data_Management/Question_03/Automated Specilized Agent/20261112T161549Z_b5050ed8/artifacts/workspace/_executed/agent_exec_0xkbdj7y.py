import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
q=json.loads((W/'quality_report.json').read_text())
print('readback',json.dumps(q['readback'],indent=2))
print('field data dictionary geometry', [r for r in __import__('pandas').read_csv(W/'field_dictionary.csv').to_dict('records') if r['layer']=='facilities_bk' and r['field']=='geometry'])
