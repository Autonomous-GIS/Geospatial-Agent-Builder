import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; text=p.read_text()
old='A 1 m endpoint screen finds {summary["endpoint_with_peer_within_1m"]:,}/{len(endpoints):,} endpoints with another feature endpoint nearby; this is only a fragmentation/inspection cue, not a graph.'
new='A 1 m endpoint screen over retained rows (including repeated geometries) finds {summary["endpoint_with_peer_within_1m"]:,}/{len(endpoints):,} endpoints with another feature endpoint nearby; this is only a fragmentation/inspection cue, not a graph.'
assert old in text
p.write_text(text.replace(old,new))
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=300)
print(r.returncode,r.stdout[-200:],r.stderr[-1000:])
print('note words',len((ws/'decision_note.md').read_text().split()))
