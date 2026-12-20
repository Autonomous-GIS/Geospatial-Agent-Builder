import os,csv
ws=os.environ['AGENT_WORKSPACE']
for fn in ['road_boundary_audit.csv','audit_note.md']:
 p=os.path.join(ws,fn); print(fn,os.path.getsize(p),'bytes')
with open(os.path.join(ws,'road_boundary_audit.csv'),newline='',encoding='utf-8') as f:
 r=csv.DictReader(f); print('columns',r.fieldnames); first=next(r); print('first source', {k:first[k] for k in ['source_fid','LINEARID','county_geoid','line_length_m','king_overlap_pct','mapped_county_geoid','audit_class']})
