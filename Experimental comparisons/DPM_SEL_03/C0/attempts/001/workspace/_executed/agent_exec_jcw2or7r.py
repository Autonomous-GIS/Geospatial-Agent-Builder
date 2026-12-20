import os, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(D+'/roads_pa.gpkg'); c=gpd.read_file(D+'/counties.geojson'); poly=c[c.GEOID=='42027'].to_crs(26918).geometry.union_all(); rp=r.to_crs(26918); ge=rp.geometry
q=r.sindex.query(c[c.GEOID=='42027'].geometry.iloc[0],predicate='intersects')
# use projected geometry state for robust length and classify
code=r.county_geoid.eq('42027').to_numpy(); spatial=r.geometry.intersects(c[c.GEOID=='42027'].geometry.iloc[0]).to_numpy(); dis=code^spatial
clip_len=np.zeros(len(r)); ix=np.where(spatial)[0]; clip_len[ix]=ge.iloc[ix].intersection(poly).length.to_numpy()/1000
print('zero length intersections',int((spatial & (clip_len<1e-9)).sum()),'positive',int((spatial & (clip_len>1e-9)).sum()))
print('spatial only positive/zero',int((~code&spatial&(clip_len>1e-9)).sum()),int((~code&spatial&(clip_len<=1e-9)).sum()))
print('code only lengths sum full km',ge.iloc[np.where(code&~spatial)[0]].length.sum()/1000)
# relevant duplicate IDs and exact duplicate geometry
subset=np.where(code|spatial)[0]; rr=r.iloc[subset].copy(); rr['geom_wkb']=rr.geometry.to_wkb();
print('selected rows',len(rr),'duplicate LINEARID rows',rr.LINEARID.duplicated(keep=False).sum(),'duplicate exact geom',rr.geom_wkb.duplicated().sum())
dup=rr[rr.LINEARID.duplicated(keep=False)].sort_values('LINEARID')
print('dup examples',dup[['LINEARID','FULLNAME','county_geoid']].head(15).to_string(index=False))
# spatial-only / codeonly approximate center centroid? distances in projected to county geometry
for label,mask in [('codeonly',code&~spatial),('spatialonly',~code&spatial)]:
 ix=np.where(mask)[0]; d=ge.iloc[ix].distance(poly)/1000
 print(label,'n',len(ix),'distance km min median max',d.min(),d.median(),d.max(),'length km median',ge.iloc[ix].length.median()/1000)
