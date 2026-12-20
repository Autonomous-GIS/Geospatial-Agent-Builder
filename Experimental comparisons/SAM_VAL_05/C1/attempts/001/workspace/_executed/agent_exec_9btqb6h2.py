import os,sys,subprocess,hashlib
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'
def run():
 r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=180)
 if r.returncode: raise RuntimeError(r.stderr)
 return (ws/'results.csv').read_bytes()
a=run();b=run();print('identical repeated output',a==b,hashlib.sha256(a).hexdigest())
print('script outputs',b.decode().splitlines()[1:])
note=(ws/'decision_note.md').read_text();print('decision words',len(note.split()),'all files',sorted(x.name for x in ws.iterdir() if x.is_file() and not x.name.startswith('_')))
