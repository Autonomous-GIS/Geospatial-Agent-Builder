import os,pathlib,json,re
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'decision_note.md'; s=p.read_text().replace('In Pinal, polygon component codes and qualified GEOIDs also agreed; ACS tract/county labels were consistent.', 'In Pinal, polygon component codes, qualified GEOIDs, and polygon tract labels agreed; ACS tract/county labels were consistent.')
p.write_text(s)
print('words',len(re.findall(r"\b[\w-]+\b",s)))
print('deliverables exist',[(f,(w/f).exists(),(w/f).stat().st_size if (w/f).exists() else 0) for f in ['results.csv','decision_note.md','analysis.py']])
print('summary',json.loads((w/'audit_summary.json').read_text()))