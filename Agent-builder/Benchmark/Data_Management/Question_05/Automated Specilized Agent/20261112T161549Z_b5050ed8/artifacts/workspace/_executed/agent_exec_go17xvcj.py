import os,collections,json
from pathlib import Path
import pandas as pd
from shapely import wkt
from shapely.geometry import Point, shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',dtype={'uid':str,'nta2020':str,'geometry':str},low_memory=False)
# geometry and bad coordinates
valid_xy=df.latitude.between(40.4,41.0)&df.longitude.between(-74.4,-73.5)
xy_zero=(df.latitude.eq(0)&df.longitude.eq(0))
print('coord valid bounding rectangle',int(valid_xy.sum()),'zero',int(xy_zero.sum()),'other outside',int((~valid_xy & ~xy_zero).sum()))
print('geometry nonnull',df.geometry.notna().sum(),'placeholder text',df.geometry.value_counts(dropna=False).head(4).to_dict())
parsed=[]; errs=0
for s in df.geometry:
 try: parsed.append(wkt.loads(s) if isinstance(s,str) else None)
 except: errs+=1; parsed.append(None)
print('WKT parse errors',errs,'geom types',dict(collections.Counter(g.geom_type for g in parsed if g is not None)))
with fiona.open(D/'nta_brooklyn.gpkg') as src:
 polys=[]; props=[]
 for ft in src: polys.append(shape(ft['geometry'])); props.append(dict(ft['properties']))
# Check lat lon point assignment for actual Brooklyn range, no null/0
names=[p['nta2020'] for p in props]
ass=[]; outside=[]; cross=[]; amb=[]
for _,r in df.iterrows():
 if not (r.latitude and r.longitude and r.latitude!=0 and r.longitude!=0): ass.append(None); continue
 p=Point(r.longitude,r.latitude)
 hits=[name for geom,name in zip(polys,names) if geom.covers(p)]
 strict=[name for geom,name in zip(polys,names) if geom.contains(p)]
 if not hits: outside.append(r.uid); ass.append(None)
 elif len(strict)==1: ass.append(strict[0])
 else: amb.append((r.uid,hits)); ass.append(hits[0])
print('valid coord point assignment: assigned',sum(a is not None for a in ass),'outside',len(outside),'ambiguous boundary',len(amb))
calc=pd.Series(ass)
nonzero=df.latitude.ne(0)&df.longitude.ne(0)
known=df.nta2020.notna()&nonzero
mismatch=known & (df.nta2020.reset_index(drop=True)!=calc)
print('stored nta known nonzero',int(known.sum()),'matches',int((known & ~mismatch).sum()),'mismatches',int(mismatch.sum()),'stored null but assignable',int((df.nta2020.isna()&calc.notna()).sum()),'zero xy with stored nta',int((xy_zero&df.nta2020.notna()).sum()))
print('mismatch samples',df.loc[mismatch,['uid','facname','latitude','longitude','nta2020','datasource']].head(8).to_dict('records'))
print('stored NTA codes not boundary', sorted(set(df.nta2020.dropna())-set(names)))
print('code distribution and boundary names count',len(names),'features',len(set(names)))
print('points by borough field',df.boro.value_counts(dropna=False).to_dict(), 'borocode',df.borocode.value_counts().to_dict())
print('city variants',df.city.value_counts(dropna=False).head(10).to_dict())
print('datasource count distribution',df.datasource.value_counts().describe().to_dict())
print('per NTA row-count range; number zero')
counts=calc.value_counts(); print('minmax',counts.min(),counts.max(),'zero coverage NTA',len(set(names)-set(calc.dropna())))
print('NTA no count',sorted(set(names)-set(calc.dropna())))
print('geometries outside extents row count geometries non-null',int(df.geometry.notna().sum()))
print('capacity nonzero',int(df.capacity.ne(0).sum()),'positive',int(df.capacity.gt(0).sum()),'negative',int(df.capacity.lt(0).sum()))
print('date-like CSV fields', [c for c in df.columns if any(s in c.lower() for s in ['date','year','time','status','active'])])
# Update task status
ws=Path(os.environ['AGENT_WORKSPACE']); s=json.loads((ws/'skill_task_state.json').read_text())
s['verified_evidence'] += [{'artifact':'analysis of facilities_brooklyn.csv against nta_brooklyn.gpkg','observations':{'rows':len(df),'missing_geometry':int(df.geometry.isna().sum()),'coordinate_zero_placeholder_records':int(xy_zero.sum()),'latlon_valid_brooklyn_rectangle':int(valid_xy.sum()),'valid_coordinate_outside_neighborhood_union':len(outside),'geometry_parse_errors':errs,'point_memberships_compared_to_recorded_nta2020':{'compared':int(known.sum()),'mismatches':int(mismatch.sum())},'NTA_without_facility_points':sorted(set(names)-set(calc.dropna())),'geometry_crs':'not declared in CSV; WKT projected coordinates appear to require CRS verification'} }]
s['completed_operations'] += ['Tested coordinate placeholders, CSV WKT parsing, candidate point-in-polygon assignment using latitude/longitude versus 2020 NTA boundaries, recorded NTA values, and per-NTA point representation']
s['next_action']='Verify authoritative source descriptions and inspect exact detailed quality results; summarize limits and fitness-for-use.'
(ws/'skill_task_state.json').write_text(json.dumps(s,indent=2))
