import geopandas as gpd, os, json, math
from shapely.geometry import mapping
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
parks=gpd.read_file(base/'park_property_footprints_nyc.gpkg'); ntas=gpd.read_file(base/'nta_brooklyn.gpkg'); sch=gpd.read_file(base/'schools_brooklyn.gpkg')
pb=parks[parks.borough.astype(str).str.upper().eq('B')].copy()
# Positional construction is important: source park index is non-contiguous after borough filtering.
anchors=gpd.GeoDataFrame({'park_row':pb.index.to_numpy()},geometry=list(pb.geometry.representative_point()),crs=pb.crs)
pj=gpd.sjoin(anchors,ntas[['nta2020','ntaname','geometry']],how='left',predicate='within')
park_nta=dict(zip(pj.park_row,pj.nta2020)); sj=gpd.sjoin(sch,ntas[['nta2020','ntaname','geometry']],how='left',predicate='within'); school_nta=dict(zip(sj.index,sj.nta2020))
name_by_id=dict(zip(ntas.nta2020.astype(str),ntas.ntaname.astype(str)))
def sc(v):
 if v is None:return None
 try:
  if hasattr(v,'item'):v=v.item()
 except:pass
 if isinstance(v,float) and (math.isnan(v) or math.isinf(v)):return None
 return v
def feat(g,p):return {'type':'Feature','geometry':mapping(g),'properties':{k:sc(v) for k,v in p.items()}}
pf=[]
for i,r in pb.iterrows():
 try:a=float(r.acres); a=None if math.isnan(a) else a
 except:a=None
 nid=park_nta.get(i)
 pf.append(feat(r.geometry.simplify(0.000025,preserve_topology=True),{'name':str(r.get('name311') or 'Unnamed park property'),'sign':str(r.get('signname') or ''),'class':str(r.get('class') or ''),'subcat':str(r.get('subcategory') or ''),'acres':a,'address':str(r.get('address') or ''),'nta':sc(nid),'nta_name':name_by_id.get(str(nid)) if nid is not None else None}))
sf=[]
for i,r in sch.iterrows():
 nid=school_nta.get(i)
 sf.append(feat(r.geometry,{'name':str(r.get('Name') or 'Unnamed school'),'ats':str(r.get('ATS') or ''),'building':str(r.get('Building_C') or ''),'location':str(r.get('Location_C') or ''),'nta':sc(nid),'nta_name':name_by_id.get(str(nid)) if nid is not None else None}))
nf=[feat(r.geometry.simplify(0.00001,preserve_topology=True),{'id':str(r.nta2020),'name':str(r.ntaname)}) for _,r in ntas.iterrows()]
pc={str(k):int(v) for k,v in pj.dropna(subset=['nta2020']).groupby('nta2020').size().items()}; shc={str(k):int(v) for k,v in sj.dropna(subset=['nta2020']).groupby('nta2020').size().items()}
assert len(pf)==628 and len(sf)==600 and len(nf)==69
assert pj.nta2020.notna().sum()==619 and sj.nta2020.notna().sum()==600
# Read existing static HTML template and replace JSON; adjust unassigned dynamic count.
path=out/'brooklyn_parks_schools_explorer.html'; old=path.read_text(encoding='utf-8')
start=old.index('const DATA='); end=old.index(';\nconst map=',start)
data={'parks':{'type':'FeatureCollection','features':pf},'schools':{'type':'FeatureCollection','features':sf},'neighborhoods':{'type':'FeatureCollection','features':nf},'parkCounts':pc,'schoolCounts':shc}
old=old[:start]+'const DATA='+json.dumps(data,separators=(',',':'),ensure_ascii=False)+old[end:]
old=old.replace('9 Brooklyn park records could not be assigned to an NTA','9 Brooklyn park records could not be assigned to an NTA')
path.write_text(old,encoding='utf-8')
print('Built',path,'bytes',path.stat().st_size,'park totals',len(pf),sum(pc.values()),'unassigned',len(pf)-sum(pc.values()),'school totals',len(sf),sum(shc.values()))
print('Null park NTA property',sum(1 for f in pf if f['properties']['nta'] is None),'null school NTA',sum(1 for f in sf if f['properties']['nta'] is None))
