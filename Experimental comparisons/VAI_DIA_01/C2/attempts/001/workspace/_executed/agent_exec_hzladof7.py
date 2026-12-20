import os,pathlib,subprocess,sys,csv,hashlib,json,math
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# Re-run deliverable generator from exact supplied inputs, ensuring artifact regeneration works.
p=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('rerun_rc',p.returncode,'stdout',p.stdout.strip(),'stderr',p.stderr[-500:])
rows=list(csv.DictReader(open(w/'coverage_audit.csv',newline='',encoding='utf-8')))
cat={r['category']:int(r['cell_count']) for r in rows if r['record_level']=='category'}
cls={int(r['class_code']):int(r['cell_count']) for r in rows if r['record_level']=='landcover_class'}
share=next(r for r in rows if r['record_level']=='developed_share')
# Independently verify grid count from source window and separate validity + geometry masks.
import rasterio, geopandas as gpd, numpy as np
from rasterio.mask import mask
from rasterio.features import geometry_mask
county=gpd.read_file(data/'counties.geojson'); k=county[(county.NAME=='King')&(county.STATEFP.astype(str).str.zfill(2)=='53')]
with rasterio.open(data/'landcover_wa.tif') as ds:
    geom=k.to_crs(ds.crs).geometry.iloc[0]
    a,tr=mask(ds,[geom],crop=True,filled=False,all_touched=False)
    inside=geometry_mask([geom],out_shape=a[0].shape,transform=tr,invert=True,all_touched=False)
    observed=inside & ~np.ma.getmaskarray(a[0]); nodata_inside=inside & np.ma.getmaskarray(a[0])
    actual={int(v):int(n) for v,n in zip(*np.unique(a[0].data[observed],return_counts=True))}
    print('input_crs',ds.crs,'res',ds.res,'nodata',ds.nodata,'tags',ds.tags(),'bounds_cover_county',all([ds.bounds.left<k.to_crs(ds.crs).total_bounds[0],ds.bounds.bottom<k.to_crs(ds.crs).total_bounds[1],ds.bounds.right>k.to_crs(ds.crs).total_bounds[2],ds.bounds.top>k.to_crs(ds.crs).total_bounds[3]]))
print('category_rows',cat,'category_sum',sum(cat.values()),'detailed_matches_source',actual==cls,'within_cells',int(inside.sum()),'valid',int(observed.sum()),'nodata_inside',int(nodata_inside.sum()))
print('share row',share)
print('note_words',len((w/'decision_note.md').read_text().split()))
print('artifacts',[(f,(w/f).stat().st_size) for f in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']])
