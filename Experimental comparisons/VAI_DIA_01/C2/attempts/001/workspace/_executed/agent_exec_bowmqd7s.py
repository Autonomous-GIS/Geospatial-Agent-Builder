import pathlib, os, subprocess, sys
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'
s=p.read_text().replace("king.boundary.plot(ax=ax,color='#222222',linewidth=.8)","king.to_crs(src.crs).boundary.plot(ax=ax,color='#222222',linewidth=.8)")
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[-1000:])
# validate row arithmetic and note size
import csv
rows=list(csv.DictReader(open(w/'coverage_audit.csv')))
print('rows',len(rows),'categories',[(x['category'],x['cell_count'],x['pct_county_grid']) for x in rows if x['record_level']=='category'])
note=(w/'decision_note.md').read_text(); print('note words',len(note.split()))
print('sizes',[(x,(w/x).stat().st_size) for x in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']])
