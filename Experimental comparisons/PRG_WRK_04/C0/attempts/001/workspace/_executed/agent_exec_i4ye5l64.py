import os, subprocess, pathlib, csv, collections
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr[:1000])
rows=list(csv.DictReader(open(w/'results.csv')))
for c in ['Centre','Allegheny']:
 x=[a for a in rows if a['county']==c]
 print(c,'classes',len(x),'pixels',x[0]['county_valid_pixels'],'sum counts',sum(int(a['pixel_count']) for a in x),'sum shares',sum(float(a['share_pct']) for a in x))
 print(sorted([(int(a['pixel_count']),a['class_name'],float(a['share_pct'])) for a in x],reverse=True)[:5])