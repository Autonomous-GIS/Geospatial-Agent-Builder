import os,csv
rows=list(csv.DictReader(open(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))))
for c in ('Allegheny','Centre'):
 d={int(r['class_code']): (int(r['pixel_count']),float(r['share_percent'])) for r in rows if r['county']==c}
 developed=sum(d[k][1] for k in [21,22,23,24]); forest=sum(d[k][1] for k in [41,42,43]); print(c,'developed',developed,'forest',forest)
