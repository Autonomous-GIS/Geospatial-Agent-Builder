import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'hospital_road_context.csv'
print('\n'.join(p.read_text().splitlines()[:3]))
