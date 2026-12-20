from pathlib import Path
import os, pandas as pd
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE'])
files=['fl_pm25_2023.png','fl_pm25_2024.png','mapped_sites.csv','map_methods.md']
for name in files:
 p=ws/name
 assert p.is_file() and p.stat().st_size>0
 if name.endswith('.png'):
  with Image.open(p) as im: print(name, p.stat().st_size, im.format, im.size, im.info.get('dpi'))
 elif name.endswith('.csv'):
  d=pd.read_csv(p); print(name,p.stat().st_size,'rows',len(d),'cols',list(d.columns),'by_year',d.groupby('year').size().to_dict())
 else: print(name,p.stat().st_size,'contains method/caveats',all(s in p.read_text() for s in ['24-HR BLK AVG','20–366','29 site IDs']))
