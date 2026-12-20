import os, csv, json, numpy as np, rasterio, geopandas as gpd
from rasterio.mask import mask
from shapely.geometry import mapping
from PIL import Image
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
with open(os.path.join(W,'map_data.csv'),newline='') as f: rows=list(csv.DictReader(f))
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as src:
 counties=gpd.read_file(os.path.join(D,'counties.geojson'))
 county=counties[(counties.GEOID.astype(str)=='42027')&(counties.NAME=='Centre')].to_crs(src.crs)
 clip,tr=mask(src,[mapping(g) for g in county.geometry],crop=True,filled=False,all_touched=False)
 valid=~np.ma.getmaskarray(clip[0]); arr=clip[0].data
 mapcode={'Developed':{21,22,23,24},'Forest':{41,42,43},'Water':{11},'Other':{31,52,71,81,82,90,95}}
 check={r['category']:int(sum(np.count_nonzero(valid & np.isin(arr,list(mapcode[r['category']]))) for _ in [0])) for r in rows[:-1]}
 reported={r['category']:int(r['pixel_count']) for r in rows[:-1]}
 print('counts_match',check==reported,'independent_counts',check)
 print('valid_cells',int(valid.sum()),'total_row',rows[-1]['pixel_count'],'projection',src.crs,'resolution',src.res,'source nodata',src.nodata)
 print('county feature count',len(county),'geometry area sqkm',county.geometry.area.sum()/1e6)
with open(os.path.join(W,'decision_note.md')) as f: note=f.read()
print('note_words',len(note.split()))
im=Image.open(os.path.join(W,'map.png')); print('map_format',im.format,'size',im.size,'mode',im.mode)
print('delivered',[ (n,os.path.getsize(os.path.join(W,n))) for n in ['map.png','map_data.csv','decision_note.md','analysis.py']])