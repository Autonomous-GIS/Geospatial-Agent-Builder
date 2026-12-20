import os,pathlib,csv,json,ast
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for name in ['results.csv','decision_note.md','analysis.py']:
 p=w/name; print(name,p.exists(),p.stat().st_size if p.exists() else None)
note=(w/'decision_note.md').read_text(); rows=list(csv.DictReader(open(w/'results.csv')))
print('note_words',len(note.split()),'rows',len(rows),'thresholds',[r['threshold_deg'] for r in rows])
for r in rows:
 assessed=int(r['developed_cells_assessed']); steep=int(r['steep_developed_cells']); pct=float(r['steep_share_of_assessed_developed_pct'])
 print('check',r['threshold_deg'],'pctcalc',100*steep/assessed,'stored',pct,'coverage',r['county_joint_coverage_pct'],r['developed_slope_coverage_pct'],'sector sum',sum(float(r[k]) for k in ['steep_developed_west_third_pct','steep_developed_middle_third_pct','steep_developed_east_third_pct']))
ast.parse((w/'analysis.py').read_text())
