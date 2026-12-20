import os,csv, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ('analysis.py','results.csv','decision_note.md'):
 p=ws/n; print(n,p.stat().st_size,'bytes')
rows=list(csv.DictReader((ws/'results.csv').open()))
for c in ('Allegheny','Centre'):
 r=[x for x in rows if x['county']==c]
 print(c,'rows',len(r),'pixel sum',sum(int(x['pixel_count']) for x in r),'share sum',sum(float(x['share_percent']) for x in r))
