import os, sys, csv, subprocess, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
r=subprocess.run([sys.executable,str(w/'analysis.py'),str(d/'landcover_pa.tif'),str(d/'counties.geojson'),str(w/'results.csv')],capture_output=True,text=True,check=True)
print(r.stdout.strip())
rows=list(csv.DictReader((w/'results.csv').open()))
print('rows',len(rows),'totals',sum(int(x['count']) for x in rows),rows[0]['valid_cell_total'])
print('sum percent',sum(float(x['percent']) for x in rows))
print('preview',rows[:3],rows[-2:])
