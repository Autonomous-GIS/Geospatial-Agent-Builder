from pathlib import Path
import os,subprocess,sys,json
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
old="fig.text(.785,.218,'Absolute counts by tract. Larger\\ntotals often reflect population size;\\nthis is not a poverty-rate or risk map.\\nTract shading does not locate people\\nwithin a tract.',\n             fontsize=9.2,va='top',linespacing=1.45,color='#454545')"
new="fig.text(.785,.218,'Absolute counts by tract.\\nLarge counts can reflect population\\nsize; this is not a rate or risk map.\\nTract shading does not show exact\\nresident locations.',\n             fontsize=8.3,va='top',linespacing=1.42,color='#454545')"
assert old in s
p.write_text(s.replace(old,new))
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('exit',r.returncode,r.stdout,r.stderr[-400:])
