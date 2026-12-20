import pathlib,csv,json,math,os,subprocess,sys
import rasterio, numpy as np
from rasterio.transform import Affine
w=pathlib.Path('/tmp/gis_run_6lqcvrmp/workspace')
for n in ['results.csv','decision_note.md','analysis.py']:
 p=w/n; print(n,p.exists(),p.stat().st_size)
rows=list(csv.DictReader((w/'results.csv').open()))
print('rows', [x['method'] for x in rows], 'coverage/valid', [(r['coverage_pct'],r['valid_cells'],r['county_center_cells']) for r in rows])
print('stats',[(r['method'],r['mean'],r['std_population'],r['min'],r['median'],r['max']) for r in rows])
print('grid',[(r['target_crs'],r['cell_size_m'],r['width'],r['height'],r['grid_origin_x_m'],r['grid_origin_y_top_m']) for r in rows])
note=(w/'decision_note.md').read_text()
print('words',len(note.split()),'declared unit warning', 'no declared vertical units' in note, 'no raster retained', 'no output raster was retained' in note)
# Independently verify target array dimensions -> raster bounds and cell alignment
r=rows[0]; tr=Affine(float(r['cell_size_m']),0,float(r['grid_origin_x_m']),0,-float(r['cell_size_m']),float(r['grid_origin_y_top_m']))
b=tr * (int(r['width']),int(r['height']))
print('transform',tr,'bounds',tr.c, b[0], b[1], tr.f)
print('aligned',tr.c%100==0,tr.f%100==0, 'same grid rows', all(k in rows[1] and rows[0][k]==rows[1][k] for k in ['target_crs','cell_size_m','width','height','grid_origin_x_m','grid_origin_y_top_m']))
