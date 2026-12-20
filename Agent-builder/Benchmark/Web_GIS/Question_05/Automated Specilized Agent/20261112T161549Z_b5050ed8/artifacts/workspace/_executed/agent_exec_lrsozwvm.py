import json,pathlib,os
r=json.loads((pathlib.Path(os.environ['AGENT_WORKSPACE'])/'evaluation_report.json').read_text());print(r.keys());print(r.get('coordinate_counts'))