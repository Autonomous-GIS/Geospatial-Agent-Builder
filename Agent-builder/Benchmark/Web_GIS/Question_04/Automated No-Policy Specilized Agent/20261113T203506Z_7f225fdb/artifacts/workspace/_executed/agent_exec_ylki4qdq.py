from pathlib import Path
import os,re,subprocess,json
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'corrected_local_explorer.html'; h=p.read_text()
h=h.replace("offset=[(w-scale*(bounds[0]+bounds[2])/2)/2,(h+scale*(bounds[1]+bounds[3])/2)/2]", "offset=[w/2-scale*(bounds[0]+bounds[2])/2,h/2+scale*(bounds[1]+bounds[3])/2]")
p.write_text(h)
# Validate features counts / unique keys / source agreement one more time
fc=json.load(open(W/'corrected_schools.geojson')); assert len(fc['features'])==120 and len({f['properties']['ATS'] for f in fc['features']})==120
assert '<script>' in h and 'https://' not in h and 'http://' not in h
# Extract script source and run syntax check when node exists
m=re.search(r'<script>(.*?)</script>',h,re.S); assert m
jsfile=W/'_explorer_check.js'; jsfile.write_text(m.group(1))
node=subprocess.run(['node','--check',str(jsfile)],capture_output=True,text=True) if subprocess.run(['sh','-c','command -v node >/dev/null']).returncode==0 else None
print('html local deps/network refs: none; geojson feature count:',len(fc['features']))
print('node syntax check:',('not available' if node is None else f'exit={node.returncode}; {node.stderr[:400]}'))
print('files:',[x.name for x in W.iterdir() if x.is_file() and x.name in ['corrected_local_explorer.html','corrected_schools.geojson','school_reconciliation_audit.csv','reconciliation_manifest.json','skill_task_state.json']])
