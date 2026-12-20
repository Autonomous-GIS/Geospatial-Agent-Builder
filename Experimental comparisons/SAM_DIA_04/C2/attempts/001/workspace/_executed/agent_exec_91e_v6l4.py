import os, subprocess, sys, csv, math
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# Fresh reproducibility run (writes same output files)
r=subprocess.run([sys.executable,str(w/'analysis.py'),'--data-dir',str(d),'--out-dir',str(w)],capture_output=True,text=True)
rows=list(csv.DictReader((w/'results.csv').open()))
vals={x['metric']:float(x['developed_percent']) for x in rows}
assert r.returncode==0, r.stderr
assert len(rows)==3
assert abs(vals['valid_cell_area_weighted_tract_average']-vals['direct_tract_footprint_percentage'])<1e-8
assert abs(vals['unweighted_tract_average']-28.6456773445)<1e-8
note=(w/'decision_note.md').read_text()
assert len(note.split())<=400
print(r.stdout)
print('Results', vals)
print('note words',len(note.split()))
for name in ['results.csv','decision_note.md','analysis.py']:
 print(name, (w/name).exists(), (w/name).stat().st_size)
print('source input',[(x.name,x.stat().st_size) for x in d.iterdir() if x.is_file()])