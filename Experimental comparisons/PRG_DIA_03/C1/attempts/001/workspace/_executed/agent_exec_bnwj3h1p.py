import os,subprocess,sys,csv
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode,'stderr',r.stderr,'stdout',r.stdout)
rows=list(csv.DictReader(open(w/'results.csv')))
print('rows',len(rows),'sum',sum(int(x['direct_pixel_count']) for x in rows),'sum_pct',sum(float(x['direct_percent_of_valid']) for x in rows),'maxdiff',max(abs(int(x['difference_window_minus_direct'])) for x in rows))