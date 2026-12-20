import os, json, hashlib, sqlite3
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from shapely import wkt
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
g=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='facilities_bk')
source_poly=gpd.read_file(D/'nta_brooklyn.gpkg',layer='nta_brooklyn')
out_poly=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='nta2020_bk_source')
# Check all non-geometry source columns on a UID-keyed comparison, with exact documented transforms.
errs=[]
code_fields=['zipcode','borocode','bin','bbl','cd','council','ct2010','ct2020','nta2010','nta2020','schooldist','policeprct']
def canonical(v):
 if pd.isna(v): return None
 s=str(v).strip().replace(',','')
 if not s: return None
 try:
  n=float(s)
  if np.isfinite(n) and n.is_integer(): return str(int(n))
 except: pass
 return s
for col in raw.columns:
 if col=='geometry':continue
 a=raw.set_index('uid')[col]; b=g.set_index('uid')[col]
 if col in code_fields:
  expected=a.map(canonical)
  actual=b.map(lambda x:None if pd.isna(x) else str(x))
  mismatch=sum((x!=y) for x,y in zip(expected,actual))
 elif col in ['xcoord','ycoord']:
  expected=pd.to_numeric(a.astype('string').str.replace(',','',regex=False),errors='coerce')
  actual=pd.to_numeric(b,errors='coerce')
  mismatch=int(np.sum(~np.isclose(expected.fillna(-1),actual.fillna(-1),rtol=0,atol=1e-12)))
 elif col in ['latitude','longitude','capacity']:
  expected=pd.to_numeric(a,errors='coerce'); actual=pd.to_numeric(b,errors='coerce')
  mismatch=int(np.sum(~np.isclose(expected.fillna(-999999),actual.fillna(-999999),rtol=0,atol=1e-12)))
 else:
  expected=a.astype('string').fillna('<NULL>')
  actual=b.astype('string').fillna('<NULL>')
  mismatch=int((expected.reset_index(drop=True)!=actual.reset_index(drop=True)).sum())
 if mismatch: errs.append((col,int(mismatch)))
# Verify geometry by source UID and polygon preservation
src_g=dict(zip(raw.uid,raw.geometry))
geom_mismatch=0
for r in g.itertuples():
 s=src_g[r.uid]
 if pd.isna(s): geom_mismatch+=int(r.geometry is not None)
 else:
  q=wkt.loads(s)
  geom_mismatch+=int(r.geometry is None or not r.geometry.equals_exact(q,1e-10))
poly_attrs=[c for c in source_poly.columns if c!='geometry']
poly_attr_mismatch={}
for c in poly_attrs:
 a=source_poly[c].astype('string').fillna('<NULL>').tolist()
 b=out_poly[c].astype('string').fillna('<NULL>').tolist()
 if a!=b: poly_attr_mismatch[c]=True
poly_geom_ok=all(a.equals(b) for a,b in zip(source_poly.geometry,out_poly.geometry))
# CSV and review checks
flat=pd.read_csv(W/'brooklyn_facilities_analysis.csv',low_memory=False)
review=pd.read_csv(W/'brooklyn_facilities_review.csv',low_memory=False)
qc=json.loads((W/'quality_report.json').read_text()); manifest=json.loads((W/'source_manifest.json').read_text())
print(json.dumps({'source_attribute_mismatches':errs,'facility_geometry_mismatches':geom_mismatch,'nta_polygon_attrs_mismatch':poly_attr_mismatch,'nta_polygon_geometry_equal':poly_geom_ok,'gpkg_facility_rows':len(g),'flat_csv_rows':len(flat),'review_rows':len(review),'review_uid_unique':review.uid.nunique(),'qc_counts':qc['nta_overlay']['join_status_counts'],'crs':{'facilities':str(g.crs),'NTA':str(out_poly.crs)},'quality_errors':len(errs)+geom_mismatch+len(poly_attr_mismatch)+int(not poly_geom_ok),'source_manifest':[(x['file'],x['sha256']) for x in manifest['source_files']]},indent=2))