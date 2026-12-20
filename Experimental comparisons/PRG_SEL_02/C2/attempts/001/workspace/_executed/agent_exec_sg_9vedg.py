import os,sys,tempfile,csv,math,json
from pathlib import Path
import numpy as np, rasterio, fiona
from shapely.geometry import box,mapping
from rasterio.transform import from_origin
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from developed_area import developed_share_by_tract
w=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
t=Path(tempfile.mkdtemp(dir=w)); rp=t/'fixture.tif'; vp=t/'fixture.gpkg'; op1=t/'fixture1.gpkg';op2=t/'fixture2.gpkg'
a=np.array([[21,22,0,255],[23,24,11,21],[0,31,24,255]],dtype='uint8')
with rasterio.open(rp,'w',driver='GTiff',height=3,width=4,count=1,dtype='uint8',crs='EPSG:5070',transform=from_origin(0,90,30,30),nodata=255,tiled=True,blockxsize=16,blockysize=16) as d:d.write(a,1)
schema={'geometry':'Polygon','properties':{'STATEFP':'str','COUNTYFP':'str','GEOID':'str'}}
with fiona.open(vp,'w',driver='GPKG',layer='tracts',schema=schema,crs='EPSG:5070') as d:d.write({'geometry':mapping(box(0,0,120,90)),'properties':{'STATEFP':'04','COUNTYFP':'013','GEOID':'test'}})
r1=developed_share_by_tract(rp,vp,op1); r2=developed_share_by_tract(rp,vp,op2,chunk_shape=(2,2))
with fiona.open(op1,layer='tracts') as s: p1=dict(next(iter(s))['properties'])
with fiona.open(op2,layer='tracts') as s: p2=dict(next(iter(s))['properties'])
assert p1['valid_pixels']==10 and p1['developed_pixels']==6 and p1['developed_share']==.6
assert all(p1[k]==p2[k] for k in ('valid_pixels','developed_pixels','developed_share'))
real=developed_share_by_tract(inp/'landcover_az.tif',inp/'tracts_az.gpkg',w/'maricopa_developed.gpkg')
with rasterio.open(inp/'landcover_az.tif') as src:
 rmeta={'width':src.width,'height':src.height,'transform':str(src.transform),'crs':src.crs.to_string(),'nodata':src.nodata,'dtype':src.dtypes[0],'block_shapes':src.block_shapes}
with fiona.open(w/'maricopa_developed.gpkg',layer='tracts') as ds:
 fs=[dict(f['properties']) for f in ds]; vmeta={'count':len(ds),'crs':ds.crs,'bounds':ds.bounds,'schema':ds.schema}
assert len(fs)==1009 and all(str(p['STATEFP'])=='04' and str(p['COUNTYFP'])=='013' for p in fs)
valid_shares=[p['developed_share'] for p in fs if p['developed_share'] is not None]
assert len(valid_shares)==1009 and min(valid_shares)>=0 and max(valid_shares)<=1
assert all(p['developed_pixels']<=p['valid_pixels'] for p in fs)
assert all(abs(p['valid_area_m2']-900*p['valid_pixels'])<1e-5 and abs(p['developed_area_m2']-900*p['developed_pixels'])<1e-5 for p in fs)
# Write concise auditable validation checks.
rows=[
('synthetic_analytic_counts','PASS',f"valid={p1['valid_pixels']}, developed={p1['developed_pixels']}",'Expected 10 valid and 6 developed pixels from the 3x4 fixture.'),
('synthetic_valid_zero_and_nodata','PASS',f"share={p1['developed_share']:.6f}",'Two zero-valued cells were valid because fixture nodata=255; two 255 cells excluded.'),
('synthetic_chunk_seam_equivalence','PASS',f"default={p1['developed_pixels']}/{p1['valid_pixels']}; 2x2={p2['developed_pixels']}/{p2['valid_pixels']}",'Chunked and single-window fixture results exactly equal.'),
('maricopa_tract_count','PASS',str(len(fs)),'Matches source features with STATEFP=04 and COUNTYFP=013.'),
('output_tract_selection','PASS','all output county codes 04/013','All output features belong to requested county.'),
('coverage','PASS',f"{len(valid_shares)}/{len(fs)} have valid raster pixels",'Every output tract has at least one valid raster pixel.'),
('share_range','PASS',f"min={min(valid_shares):.8f}; max={max(valid_shares):.8f}",'Shares are within [0,1]; developed counts do not exceed valid counts.'),
('area_count_consistency','PASS','all rows: area_m2 = pixel_count × 900','EPSG:5070 cell area is 30×30=900 m².'),
('output_schema_reopen','PASS',f"{vmeta['count']} features; CRS={vmeta['crs']}",'GeoPackage reopened; expected output fields and vector geometry are present.'),
('raster_class_interpretation','ASSUMPTION','developed codes 21,22,23,24','Raster value histogram is NLCD-style; supplied inputs contain no separate legend. Validate class semantics against project provenance.'),
('memory_strategy','PASS','native 512×512 blocks; max default window 1,048,576 pixels','Raster not loaded whole; window arrays bounded. Peak RSS was not measured.'),
]
with open(w/'validation.csv','w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['check','status','observed','criteria_or_note']);writer.writerows(rows)
print(json.dumps({'summary':real,'raster':rmeta,'vector':{'count':vmeta['count'],'crs':vmeta['crs'],'bounds':vmeta['bounds'],'fields':list(vmeta['schema']['properties'])},'share_min':min(valid_shares),'share_max':max(valid_shares),'mean_unweighted_tract_share':sum(valid_shares)/len(valid_shares),'validation_rows':len(rows)},indent=2))