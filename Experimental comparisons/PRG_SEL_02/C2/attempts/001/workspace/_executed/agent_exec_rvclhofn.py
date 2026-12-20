import os,csv,fiona,rasterio,json, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
with open(w/'validation.csv') as f: rows=list(csv.DictReader(f))
with fiona.open(w/'maricopa_developed.gpkg',layer='tracts') as src:
 fs=[dict(x['properties']) for x in src]; crs=str(src.crs); fields=list(src.schema['properties'])
print('validation',rows)
print('summary',len(fs),crs,fields,'valid sum',sum(x['valid_pixels'] for x in fs),'dev sum',sum(x['developed_pixels'] for x in fs),'mean',sum(x['developed_share'] for x in fs)/len(fs))
assert all(k in fields for k in ['developed_share','developed_area_m2','valid_area_m2','developed_pixels','valid_pixels'])
# update first validation metadata note with fields asserted (already tested now)
rows2=[]
for r in rows:
 if r['check']=='output_schema_reopen':
  r['observed']=f"{len(fs)} features; CRS={crs}; fields present"
 rows2.append(r)
with open(w/'validation.csv','w',newline='') as f:
 out=csv.DictWriter(f,fieldnames=['check','status','observed','criteria_or_note']);out.writeheader();out.writerows(rows2)
state_path=w/'skill_task_state.json';st=json.load(open(state_path)); st['completed_operations'] += ['Implemented developed_area.py with blockwise raster processing, tract STRtree, explicit developed codes and output attributes.','Ran synthetic analytic and 2x2 chunk-equivalence tests (10 valid pixels, 6 developed; exact 0.6 share, including valid zero and nodata holes).','Processed Maricopa County tracts and reopened/checked output GeoPackage.','Created validation.csv with synthetic and output QA checks.']
st['artifacts']=[{'path':'developed_area.py','description':'Reusable bounded-window calculation function and CLI.'},{'path':'maricopa_developed.gpkg','description':f'{len(fs)} Maricopa tract features with developed/valid pixel counts, areas and shares.'},{'path':'validation.csv','description':'Validation results and documented assumptions.'}]
st['computed_summary']={'tracts':len(fs),'tracts_with_valid_raster':len(fs),'valid_pixels':sum(x['valid_pixels'] for x in fs),'developed_pixels':sum(x['developed_pixels'] for x in fs),'developed_area_m2':sum(x['developed_area_m2'] for x in fs),'valid_area_m2':sum(x['valid_area_m2'] for x in fs),'unweighted_mean_tract_share':sum(x['developed_share'] for x in fs)/len(fs),'share_min':min(x['developed_share'] for x in fs),'share_max':max(x['developed_share'] for x in fs)}
st['unresolved_assumptions']=['Peak RSS was not measured; memory is bounded algorithmically by window cap and raster blocks, rather than empirically benchmarked.','Developed class semantics need confirmation against the raster product legend; values 21-24 are assumed NLCD-style developed classes.','Pixel-center rule and valid raster pixel denominator are stated choices; different all-touched or denominator policy would alter outputs.']
st['next_action']='Deliver files and explain class/denominator/boundary assumptions and validation.'
json.dump(st,open(state_path,'w'),indent=2)
print(json.dumps(st['computed_summary'],indent=2))