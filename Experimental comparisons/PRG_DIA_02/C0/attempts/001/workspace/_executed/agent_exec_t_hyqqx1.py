import json,os
w=os.environ['AGENT_WORKSPACE']; d=json.load(open(w+'/king_elevation_summary.json'))
print(json.dumps(d,indent=2)[:5000]);print(open(w+'/elevation_audit.md').read())
# syntax validation and consistency
compile(open(w+'/king_elevation.py').read(),w+'/king_elevation.py','exec')
print('files',[(n,os.path.getsize(w+'/'+n)) for n in ['king_elevation.py','king_elevation_summary.json','elevation_audit.md']])