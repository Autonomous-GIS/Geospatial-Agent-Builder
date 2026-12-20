import os,pathlib,json,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); q=json.loads((w/'road_context_qa.json').read_text()); print(json.dumps(q,indent=2))
