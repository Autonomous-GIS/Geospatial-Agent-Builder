import json,os,pathlib,geopandas as gpd
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=json.loads((W/'park_nta_membership.json').read_text());s=json.loads((W/'school_nta_membership.json').read_text());print('BK0261',len(p.get('BK0261',[])),len(s.get('BK0261',[])))
