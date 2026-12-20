import pathlib, os, subprocess, sys
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'
s=p.read_text(); s=s.replace("ax.legend([Patch(facecolor=colors[i],edgecolor='none',label=x) for i,x in enumerate(labels)],loc=", "ax.legend(handles=[Patch(facecolor=colors[i],edgecolor='none',label=x) for i,x in enumerate(labels)],loc=")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[-2000:])
for n in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']:
 q=w/n; print(n,q.exists(),q.stat().st_size if q.exists() else '-')
