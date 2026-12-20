import pathlib, os, subprocess, sys
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('box(1,1,2,2), box(.5,0,1.5,1)', 'box(2,1,3,2), box(.5,0,1.5,1)')
p.write_text(s)
res=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('exit',res.returncode);print(res.stdout);print(res.stderr)
