import os,csv,collections
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
rows=list(csv.DictReader(open(p)))
for c in ['Allegheny','Centre']:
 rr=[r for r in rows if r['county']==c]
 total=sum(int(x['pixel_count']) for x in rr)
 print(c,'classes',len(rr),'valid pixels',total,'sumshares',sum(float(x['share_percent']) for x in rr))
 for x in sorted(rr,key=lambda x:int(x['pixel_count']),reverse=True)[:6]:
  print(x['class_code'],x['class_name'],x['pixel_count'],round(float(x['share_percent']),3))
print('CSV first rows',rows[:4])
