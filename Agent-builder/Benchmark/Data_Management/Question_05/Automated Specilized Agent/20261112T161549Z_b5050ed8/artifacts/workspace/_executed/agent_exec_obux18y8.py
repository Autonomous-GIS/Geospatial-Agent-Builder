import os,json,collections, math
from pathlib import Path
import pandas as pd
from shapely import wkt
from shapely.geometry import Point, shape
import fiona
D=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'facilities_brooklyn.csv', dtype={'uid':str,'zipcode':str,'nta2010':str,'nta2020':str,'ct2010':str,'ct2020':str,'borocode':str,'geometry':str}, low_memory=False)
print('rows',len(df),'columns',len(df.columns)); print('columns',list(df.columns))
print('null percentages top')
print((df.isna().mean().sort_values(ascending=False).head(20)*100).round(1).to_dict())
for c in ['uid','facname','address','latitude','longitude','nta2020','facgroup','facsubgrp','factype','capacity','captype','optype','opname','opabbrev','datasource','facdomain','servarea']:
 if c in df:
  print('\n',c,'nunique',df[c].nunique(dropna=True),'null',df[c].isna().sum(),'top',df[c].value_counts(dropna=False).head(10).to_dict())
print('\nUID dup',df.uid.duplicated().sum(), 'UID null',df.uid.isna().sum())
# source/datasource / category distribution
for c in ['facdomain','facgroup','servarea','datasource','optype','captype']:
 print('\n',c,df[c].value_counts(dropna=False).to_dict())
# numeric ranges
for c in ['latitude','longitude','capacity','addressnum','borocode','zipcode','nta2020']:
 if c in ['latitude','longitude','capacity','addressnum']:
  print(c,df[c].describe(percentiles=[.01,.5,.99]).to_dict())
# Geometry parse and coordinate comparison to lat lon
wkt_g=[]; bad=0
for s in df.geometry:
 try: wkt_g.append(wkt.loads(s))
 except: wkt_g.append(None); bad+=1
print('bad WKT',bad, 'geom types',collections.Counter(g.geom_type for g in wkt_g if g))
for i in [0,1,2,10,100,1000]:
 g=wkt_g[i]
 print('coord sample',i,(g.x,g.y) if g else None,'latlon',df.loc[i,['latitude','longitude']].tolist())
# polygon read
with fiona.open(D/'nta_brooklyn.gpkg') as src:
 polys=[]; props=[]
 for ft in src:
  polys.append(shape(ft['geometry'])); props.append(dict(ft['properties']))
print('boundary identifiers unique', len(set(p['nta2020'] for p in props)), 'invalid',sum(not g.is_valid for g in polys), 'empty',sum(g.is_empty for g in polys))
print('poly area degrees sum',sum(g.area for g in polys),'union area', __import__('shapely').union_all(polys).area)
# assign using GPS lat/lon; distinguish interior, boundary no duplicate; compare stored code
assigned=[]; on_boundary=0; outside=0; multiple=0
for _,r in df.iterrows():
 p=Point(r.longitude,r.latitude) if pd.notna(r.longitude) and pd.notna(r.latitude) else None
 hits=[pr['nta2020'] for g,pr in zip(polys,props) if p and g.covers(p)]
 if not hits: outside+=1; assigned.append(None)
 else:
  if len(hits)>1: multiple+=1
  # prefer contains strictly
  strict=[pr['nta2020'] for g,pr in zip(polys,props) if p and g.contains(p)]
  if len(strict)==1: assigned.append(strict[0])
  else: assigned.append(hits[0]); on_boundary+=1
print('point poly counts outside',outside,'multiple covers',multiple,'ambiguous (not exactly one strict)',on_boundary)
print('stored nta2020 missing',df.nta2020.isna().sum(),'distinct stored',df.nta2020.nunique())
valid=df.nta2020.notna()
print('stored code not in boundaries',sorted(set(df.nta2020.dropna())-set(p['nta2020'] for p in props))[:30])
compare=pd.DataFrame({'stored':df.nta2020,'calc':assigned})
print('stored vs calculated matches',((compare.stored==compare.calc)&compare.stored.notna()).sum(),'nonmatch',((compare.stored!=compare.calc)&compare.stored.notna()).sum(),'null stored with calc',((compare.stored.isna())&compare.calc.notna()).sum())
print('mismatch examples')
print(df.loc[(df.nta2020!=pd.Series(assigned)) & df.nta2020.notna(), ['uid','facname','latitude','longitude','nta2020','nta2010','datasource']].head(12).to_string(index=False))
# state update
state_path=ws/'skill_task_state.json'; s=json.loads(state_path.read_text());
s['verified_evidence']=[{'artifact':'data/facilities_brooklyn.csv','observations':'10,030 records; 39 columns; columns include facilities name/address, geographic coordinates and WKT geometry, administrative assignments, facgroup/facsubgrp/factype, capacity/captype, operator, source, domain, and servarea. File contains no visible source date/metadata beyond fields. UID uniqueness and field-quality checks pending.'},{'artifact':'data/nta_brooklyn.gpkg layer nta_brooklyn','observations':'69 MultiPolygon NTA features, EPSG:4326; attributes include nta2020/ntaname, borough, type, community-district-equivalent, source/editor timestamps (2026-11-02); extent Brooklyn.'}]
s['completed_operations']=['Inventoried files','Inspected tabular and boundary schemas, initial sample and CRS/extent','Computed field completeness, classifications, identifier uniqueness, geometry-coordinate quality, and point-in-polygon comparison']
s['next_action']='Interpret diagnostic results; check temporal/source documentation, boundary and borough coverage, duplicates, capacity/operational status, and write evidence summary.'
state_path.write_text(json.dumps(s,indent=2))
