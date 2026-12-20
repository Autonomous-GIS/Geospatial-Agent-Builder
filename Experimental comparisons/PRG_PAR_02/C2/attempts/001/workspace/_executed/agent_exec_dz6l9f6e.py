import json,os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'grid_checks.json'; d=json.load(open(p));
print('elevation source transform:',d['inputs']['elevation']['transform'])
print('lc source transform:',d['inputs']['landcover']['transform'])
