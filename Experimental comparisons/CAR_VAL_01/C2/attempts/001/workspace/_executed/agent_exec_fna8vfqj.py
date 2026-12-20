import os,csv, re, json
from pathlib import Path
from PIL import Image
import rasterio, numpy as np
ws=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
files=['king_landcover_map.png','king_landcover_areas.csv','map_check.md']
print({f:(ws/f).exists() and (ws/f).stat().st_size for f in files})
rows=list(csv.DictReader((ws/files[1]).open()))
print('csv headers',rows[0].keys(),'rows',len(rows),'total row',rows[-1])
vals=[int(r['pixel_count']) for r in rows[:-1]]
areas=[float(r['area_sq_km']) for r in rows[:-1]]
pcts=[float(r['percent_of_valid_raster_area']) for r in rows[:-1]]
print('sum count/area/pct',sum(vals),sum(areas),sum(pcts),'class codes',[r['class_code'] for r in rows[:-1]])
im=Image.open(ws/files[0]); print('image',im.size,im.mode)
rep=(ws/files[2]).read_text(); print('report mentions year limitation', 'date/version' in rep, 'published table missing', 'not supplied' in rep)
