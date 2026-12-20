import os, shutil, subprocess, pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); print('node',shutil.which('node'))
if shutil.which('node'):
 s=(W/'index.html').read_text(); js=s.split('<script>')[-1].split('</script>')[0]; p=W/'appcheck.js';p.write_text(js); r=subprocess.run(['node','--check',str(p)],capture_output=True,text=True);print(r.returncode,r.stderr[:1000])
