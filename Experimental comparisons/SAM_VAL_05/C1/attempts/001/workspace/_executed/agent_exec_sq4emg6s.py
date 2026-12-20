from pathlib import Path
import os,subprocess,sys
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text().replace("a = mask(src, [geom], crop=True, filled=True, nodata=src.nodata,\n                     all_touched=False)[0, :, :]", "a = mask(src, [geom], crop=True, filled=True, nodata=src.nodata,\n                     all_touched=False)[0][0]")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=180)
print('exit',r.returncode);print(r.stdout);print(r.stderr[:2000])