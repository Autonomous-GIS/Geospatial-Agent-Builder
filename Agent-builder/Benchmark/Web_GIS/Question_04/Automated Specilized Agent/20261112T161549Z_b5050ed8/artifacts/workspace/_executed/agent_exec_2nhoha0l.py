import os,re,json,subprocess
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'brooklyn_school_explorer.html'
s=p.read_text(); m=re.findall(r'<script>(.*?)</script>',s,re.S)
assert len(m)==1
src='new Function('+json.dumps(m[0])+');'
r=subprocess.run(['gjs','-c',src],capture_output=True,text=True)
print('gjs syntax check exit',r.returncode,'stdout',r.stdout[:500],'stderr',r.stderr[:1200])
