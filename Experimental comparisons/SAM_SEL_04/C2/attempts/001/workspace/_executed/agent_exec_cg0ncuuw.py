import pathlib, os, subprocess, sys
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace('box(3,0,4,1)', 'box(5,0,6,1)'); p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr)
