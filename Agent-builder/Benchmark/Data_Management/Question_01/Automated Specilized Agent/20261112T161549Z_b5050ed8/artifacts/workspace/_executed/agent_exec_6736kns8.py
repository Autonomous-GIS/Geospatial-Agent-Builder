import csv, os, pandas as pd, numpy as np
from pathlib import Path
f=Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'
with open(f,encoding='utf-8-sig',newline='') as h:
 r=csv.DictReader(h)
 rows=[next(r) for _ in range(10)]
for col in ['zipcode','ct2010','ct2020','schooldist','capacity','cd','council','policeprct','xcoord','ycoord','bin','bbl']:
 with open(f,encoding='utf-8-sig',newline='') as h:
  rr=csv.DictReader(h); vals=[]
  for row in rr:
   if row[col] not in ('',None): vals.append(row[col])
 print(col,'raw examples',vals[:12],'count',len(vals),'distinct',len(set(vals)),'minmax', (min(vals),max(vals)) if vals else None)
