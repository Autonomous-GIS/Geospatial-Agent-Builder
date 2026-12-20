import os,csv
ws=os.environ['AGENT_WORKSPACE']
note=open(ws+'/decision_note.md').read()
print('note words',len(note.split()))
with open(ws+'/coverage_audit.csv') as f:
 rows=list(csv.DictReader(f))
print('csv rows',len(rows),'coverage total',sum(int(r['pixel_count']) for r in rows if r['record_type']=='coverage_class'))
print('metrics',[(r['label'],r['percent'],r['denominator_pixels']) for r in rows if r['record_type']=='denominator_comparison'])
print('files',[(n,os.path.getsize(os.path.join(ws,n))) for n in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']])
