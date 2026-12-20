import os,pathlib,csv,fiona
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for name in ['validated_facilities.gpkg','validation.csv','decision_note.md','analysis.py']:
 p=ws/name; print(name,p.stat().st_size)
with fiona.open(ws/'validated_facilities.gpkg',layer='validated_facilities') as f:
 print('layer',len(f),f.crs, f.schema)
rows=list(csv.DictReader(open(ws/'validation.csv',encoding='utf-8')))
print('validation',len(rows),'preserved',sum(r['record_preserved']=='YES' for r in rows))
for r in rows:
 if r['inside_supplied_pima_boundary']=='NO': print('outside',r['hospital_id'],r['outside_boundary_distance_m'],r['source_longitude'],r['source_latitude'])
print((ws/'decision_note.md').read_text())
