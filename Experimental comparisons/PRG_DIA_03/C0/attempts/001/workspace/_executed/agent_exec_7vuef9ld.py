import os,re,csv
w=os.environ['AGENT_WORKSPACE']
n=open(os.path.join(w,'decision_note.md')).read(); print('words',len(re.findall(r"\b[\w×.-]+\b",n)))
with open(os.path.join(w,'results.csv')) as f:
 rows=list(csv.DictReader(f))
print('rows',len(rows),'all exact',all(int(x['windowed_minus_direct_pixels'])==0 for x in rows),'sum',sum(int(x['direct_pixel_count']) for x in rows))
