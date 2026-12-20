from pathlib import Path
import os,subprocess,sys
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
s=s.replace('COLORS = ["#fff7ec",', 'COLORS = ["#f7f7f7",')
s=s.replace("title='Estimated residents below poverty\\nper tract',\n                   loc='upper left', bbox_to_anchor=(.785,.77)", "title='Count per tract',\n                   loc='upper left', bbox_to_anchor=(.785,.88)")
s=s.replace("inset=fig.add_axes([.785,.43,.19,.23])", "inset=fig.add_axes([.795,.35,.18,.20])")
s=s.replace("fig.text(.785,.30,'What this shows'", "fig.text(.785,.25,'What this shows'")
s=s.replace("fig.text(.785,.265,'Absolute estimated counts by tract.\\nLarger totals often reflect larger\\npopulations; this is not a poverty-rate\\nor risk map. Tract shading does not\\nlocate residents within each tract.',", "fig.text(.785,.218,'Absolute counts by tract. Larger\\ntotals often reflect population size;\\nthis is not a poverty-rate or risk map.\\nTract shading does not locate people\\nwithin a tract.',")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[-500:])