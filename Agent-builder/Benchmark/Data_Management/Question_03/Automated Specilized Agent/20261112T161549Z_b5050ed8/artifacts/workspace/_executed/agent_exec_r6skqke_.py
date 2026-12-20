import os,json
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd
from shapely import wkt
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False); g=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='facilities_bk')
source_poly=gpd.read_file(D/'nta_brooklyn.gpkg',layer='nta_brooklyn'); out_poly=gpd.read_file(W/'brooklyn_facilities.gpkg',layer='nta2020_bk_source')
ra=raw.set_index('uid'); ga=g.set_index('uid'); errs=[]
code_fields=['zipcode','borocode','bin','bbl','cd','council','ct2010','ct2020','nta2010','nta2020','schooldist','policeprct']
def canonical(v):
 if pd.isna(v): return None
 s=str(v).strip().replace(',','')
 if not s:return None
 try:
  n=float(s)
  if np.isfinite(n) and n.is_integer():return str(int(n))
 except:pass
 return s
for col in raw.columns:
 if col in ('geometry','uid'): continue
 a=ra[col];b=ga[col]
 if col in code_fields:
  expected=a.map(canonical); actual=b.map(lambda x:None if pd.isna(x) else str(x)); mismatch=int((expected.fillna('<NULL>')!=actual.fillna('<NULL>')).sum())
 elif col in ['xcoord','ycoord']:
  expected=pd.to_numeric(a.astype('string').str.replace(',','',regex=False),errors='coerce'); actual=pd.to_numeric(b,errors='coerce')
  mismatch=int(np.sum(~np.isclose(expected.fillna(-999999),actual.fillna(-999999),rtol=0,atol=1e-12)))
 elif col in ['latitude','longitude','capacity']:
  expected=pd.to_numeric(a,errors='coerce');actual=pd.to_numeric(b,errors='coerce')
  mismatch=int(np.sum(~np.isclose(expected.fillna(-999999),actual.fillna(-999999),rtol=0,atol=1e-12)))
 else:
  expected=a.astype('string').fillna('<NULL>');actual=b.astype('string').fillna('<NULL>')
  mismatch=int((expected!=actual).sum())
 if mismatch: errs.append((col,mismatch))
src_geom=dict(zip(raw.uid,raw.geometry)); geom_mis=0
for row in g.itertuples():
 s=src_geom[row.uid]
 if pd.isna(s): geom_mis+=int(row.geometry is not None)
 else:
  q=wkt.loads(s);geom_mis+=int(row.geometry is None or not row.geometry.equals_exact(q,1e-10))
poly_attrs=[c for c in source_poly.columns if c!='geometry']; p_mis=[]
for c in poly_attrs:
 a=source_poly[c].astype('string').fillna('<NULL>').tolist(); b=out_poly[c].astype('string').fillna('<NULL>').tolist()
 if a!=b:p_mis.append(c)
poly_geom_ok=all(a.equals(b) for a,b in zip(source_poly.geometry,out_poly.geometry))
flat=pd.read_csv(W/'brooklyn_facilities_analysis.csv',low_memory=False);review=pd.read_csv(W/'brooklyn_facilities_review.csv',low_memory=False)
qc=json.loads((W/'quality_report.json').read_text());manifest=json.loads((W/'source_manifest.json').read_text())
print(json.dumps({'source_attribute_mismatches':errs,'facility_geometry_mismatches':geom_mis,'nta_polygon_attrs_mismatch':p_mis,'nta_polygon_geometry_equal':poly_geom_ok,'gpkg_facility_rows':len(g),'flat_csv_rows':len(flat),'review_rows':len(review),'review_uid_unique':int(review.uid.nunique()),'qc_join_status':qc['nta_overlay']['join_status_counts'],'crs':{'facilities':str(g.crs),'NTA':str(out_poly.crs)},'source_checksums':[(x['file'],x['sha256']) for x in manifest['source_files']]},indent=2))