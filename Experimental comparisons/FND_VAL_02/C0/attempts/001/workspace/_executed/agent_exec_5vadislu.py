import os, fiona, json, csv, math, time
import numpy as np, pandas as pd
from shapely.geometry import shape
from shapely.ops import transform as ops_transform
from shapely.strtree import STRtree
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
county_file=os.path.join(base,'counties.geojson'); roadpath=os.path.join(base,'roads_wa.gpkg')
raw=json.load(open(county_file))
counties=[]
for f in raw['features']:
 p=f['properties']
 if p['STATEFP']=='53': counties.append((p['GEOID'],p['NAME'],shape(f['geometry'])))
assert len(counties)==39 and any(x[0]=='53033' for x in counties)
tr=Transformer.from_crs('EPSG:4326','EPSG:32610',always_xy=True)
def proj(g): return ops_transform(tr.transform,g)
polys=[proj(g) for _,_,g in counties]; tree=STRtree(polys); kingidx=next(i for i,x in enumerate(counties) if x[0]=='53033')
rows=[]; t=time.time()
with fiona.open(roadpath,layer='roads') as src:
 assert src.crs.to_epsg()==4326
 for f in src:
  props=dict(f['properties'])
  if props['county_geoid']!='53033': continue
  geom=shape(f['geometry']); pg=proj(geom); total=pg.length
  overlap={}
  for idx in tree.query(pg):
   idx=int(idx); ln=pg.intersection(polys[idx]).length
   if ln>0: overlap[idx]=ln
  kinglen=overlap.get(kingidx,0.0)
  pct=(kinglen/total*100) if total>0 else 0.0
  # Any shared line length >1 m used for mapped-county attribution, excluding point touches/slivers.
  substantial={i:v for i,v in overlap.items() if v>1.0}
  if substantial:
   m=max(substantial.values())
   dominant='|'.join(sorted(counties[i][0] for i,v in substantial.items() if m-v < 0.01))
  else: dominant=''
  full_detail=';'.join(f'{counties[i][0]}:{overlap[i]:.2f}' for i in sorted(overlap,key=lambda i:(-overlap[i],counties[i][0])) if overlap[i]>1.0)
  other_detail=';'.join(f'{counties[i][0]}:{overlap[i]:.2f}' for i in sorted(overlap,key=lambda i:(-overlap[i],counties[i][0])) if i!=kingidx and overlap[i]>1.0)
  cls='aligned_>=99%' if pct>=99 else ('partial_overlap' if pct>0 else 'no_King_overlap')
  rows.append({'source_fid':f.id,**props,'source_geometry_wkt':geom.wkt,
   'line_length_m':total,'king_overlap_length_m':kinglen,'king_overlap_pct':pct,
   'outside_king_length_m':max(0.0,total-kinglen),'mapped_county_geoid':dominant,
   'mapped_county_name':'|'.join(counties[i][1] for i in sorted(substantial,key=lambda i:counties[i][0]) if counties[i][0] in dominant.split('|')) if dominant else '',
   'county_overlap_detail_m':full_detail,'other_county_overlap_detail_m':other_detail,'audit_class':cls})
print('computed',len(rows),'seconds',round(time.time()-t,2))
df=pd.DataFrame(rows)
print('county intersection threshold counts',df.audit_class.value_counts().to_dict())
print('>=99%',int((df.king_overlap_pct>=99).sum()),'out of',len(df),'pct',100*(df.king_overlap_pct>=99).mean())
print('no King overlap',int((df.king_overlap_pct==0).sum()),'partial positive below99',int(((df.king_overlap_pct>0)&(df.king_overlap_pct<99)).sum()))
print('mapped not King',int((df.mapped_county_geoid!='').sum()-df.mapped_county_geoid.str.split('|').apply(lambda v:'53033' in v).sum()),'unique dominant dist',df.mapped_county_geoid.value_counts().head(10).to_dict())
print('line length km',df.line_length_m.sum()/1000,'king km',df.king_overlap_length_m.sum()/1000,'outside km',df.outside_king_length_m.sum()/1000)
print('fraction quantiles',df.king_overlap_pct.quantile([0,.01,.05,.5,.95,.99,1]).to_dict())
print('zero with other county detail',int(((df.king_overlap_pct==0)&(df.other_county_overlap_detail_m!='')).sum()),'zero no polygon',int(((df.king_overlap_pct==0)&(df.county_overlap_detail_m=='')).sum()))

csvp=os.path.join(ws,'road_boundary_audit.csv')
df.to_csv(csvp,index=False,encoding='utf-8',float_format='%.6f')
# Write explanatory methodology and scope
note=f'''# King County road-boundary audit

## Result

Compared **{len(df):,}** road records whose source `county_geoid` is `53033` (King County) with the supplied county polygons. By road-line length, **{int((df.king_overlap_pct>=99).sum()):,} ({(df.king_overlap_pct>=99).mean()*100:.2f}%)** have at least 99% of their mapped length inside the King County polygon. **{int(((df.king_overlap_pct>0)&(df.king_overlap_pct<99)).sum()):,}** have some, but less than 99%, inside; **{int((df.king_overlap_pct==0).sum()):,}** have no positive-length intersection with King County. In total, the selected lines measure **{df.line_length_m.sum()/1000:,.1f} km**; **{df.king_overlap_length_m.sum()/1000:,.1f} km** intersects King and **{df.outside_king_length_m.sum()/1000:,.1f} km** lies outside it by this measure.

This is a geometry-to-boundary consistency check, not a determination that the source county attribution is legally or administratively wrong. The largest observed overlaps with another supplied Washington county polygon appear in the CSV; boundary-adjacent roads, positional differences, generalized/shoreline polygon edges, and data vintage differences can all produce apparent discrepancies.

## Method

- Read `roads_wa.gpkg`, layer `roads` (EPSG:4326), and retained every record with `county_geoid=53033`; no source rows were removed or edited.
- Read `counties.geojson`, selecting the 39 Washington counties (`STATEFP=53`) and the polygon with `GEOID=53033` (King). Projected the road lines and polygons to **EPSG:32610 (WGS 84 / UTM zone 10N)** for length calculations.
- For each source line, measured its full length and its lineal intersection length with King. `king_overlap_pct` is 100 × (King intersection length / full line length). The outside length is full length minus the King intersection length. Point-only touches contribute zero length.
- `mapped_county_geoid` is the county (or tied counties) with greatest positive intersection length among county intersections exceeding 1 m; this 1 m cutoff only excludes negligible touches/slivers for the dominant-county label. `county_overlap_detail_m` and `other_county_overlap_detail_m` list intersected county GEOIDs and lengths over 1 m. Lengths can be double-counted across polygons where a road follows a shared boundary.
- `audit_class` uses a transparent 99% threshold: `aligned_>=99%`, `partial_overlap` (some King overlap, less than 99%), and `no_King_overlap`.

## Deliverables and retention

`road_boundary_audit.csv` contains all **{len(df):,}** King-associated source records, all original attribute columns (`LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`), the source GeoPackage feature ID, and the original line geometry as WKT, followed by the audit fields. Input files were left unchanged.

## Limitations

The result depends on the supplied boundary and road data and their relative positional accuracy. The CSV flags geometric disagreement; it does not resolve its cause, validate road names/identifiers, or infer a road's jurisdiction from address or ownership information. Shared-border intersections may be counted in both counties, so county overlap details are not an exclusive partition of road length.
'''
open(os.path.join(ws,'audit_note.md'),'w',encoding='utf-8').write(note)
print('written',csvp,os.path.getsize(csvp),'bytes; note',os.path.getsize(os.path.join(ws,'audit_note.md')))
