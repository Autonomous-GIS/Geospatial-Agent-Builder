import os,json,collections,html,math
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
service=json.load(open(D/'web_service_features.geojson'))
mapexp=json.load(open(D/'web_map_features.geojson'))
A=service['features']; B=mapexp['features']
byA={f['properties']['ATS']:f for f in A}; byB={f['properties']['ATS']:f for f in B}
# Validate unique identifiers before matching
assert len(byA)==len(A) and len(byB)==len(B)
assert len({f['properties']['web_id'] for f in A})==len(A)
assert len({f['properties']['web_id'] for f in B})==len(B)
# Union from both snapshots, matched ATS + web_id. Keep service's feature unchanged for shared records,
# attach snapshot-presence lineage. (There are currently no map-only records.)
reconciled=[]; shared_differences=[]
for ats in sorted(set(byA)|set(byB)):
 fa=byA.get(ats); fb=byB.get(ats)
 chosen=fa if fa is not None else fb
 if fa and fb:
  assert fa['properties']['web_id']==fb['properties']['web_id']
  diffs={}
  for field in sorted(set(fa['properties'])|set(fb['properties'])):
   if fa['properties'].get(field)!=fb['properties'].get(field): diffs[field]=[fa['properties'].get(field),fb['properties'].get(field)]
  if fa['geometry']!=fb['geometry']: diffs['geometry']=[fa['geometry'],fb['geometry']]
  if diffs: shared_differences.append({'ATS':ats,'differences':diffs})
 f=json.loads(json.dumps(chosen))
 p=f['properties']
 p['in_feature_service_snapshot']=fa is not None
 p['in_map_export_snapshot']=fb is not None
 p['snapshot_reconciliation']='matched_identically' if fa and fb else ('feature_service_snapshot_only' if fa else 'map_export_snapshot_only')
 reconciled.append(f)
# geojson with explicit provenance foreign member
gj={'type':'FeatureCollection','name':'reconciled_school_records','reconciliation':{
 'method':'Union of supplied snapshots matched by ATS; web_id cross-checked. Matched fields/geometries retained without value changes.',
 'source_snapshots':['web_service_features.geojson','web_map_features.geojson'],
 'snapshot_dates':'not supplied','crs_metadata':'not supplied; original geometry coordinates retained'},'features':reconciled}
(W/'reconciled_school_records.geojson').write_text(json.dumps(gj,ensure_ascii=False,indent=2)+'\n')
# detailed report
missing=sorted(set(byA)-set(byB)); maponly=sorted(set(byB)-set(byA))
missing_rows=[]
for ats in missing:
 p=byA[ats]['properties']; missing_rows.append({k:p[k] for k in ['ATS','web_id','Name','Building_C','Location_C','Geographic','Latitude','Longitude']})
# distributions and duplicate groups

def dup_groups(fs,keyfn):
 d=collections.defaultdict(list)
 for f in fs: d[keyfn(f)].append(f['properties']['ATS'])
 return [{'key':list(k) if isinstance(k,tuple) else k,'ATS':sorted(v)} for k,v in d.items() if len(v)>1]
service_building_dups=dup_groups(A,lambda f:f['properties']['Building_C'])
service_coord_dups=dup_groups(A,lambda f:tuple(f['geometry']['coordinates']))
map_building_dups=dup_groups(B,lambda f:f['properties']['Building_C'])
# shared fields equal? entire properties and geometry exact, already check
pattern=sorted(int(x['properties']['web_id'].split('_')[1]) for x in A if x['properties']['ATS'] in missing)
report={
 'title':'Snapshot reconciliation: Brooklyn School Explorer',
 'method':{'join_key':'ATS','cross_check':'web_id','reconciliation_output':'Union of records from the two provided snapshots. If present in both, retain their shared attribute/geometry values and mark both presences. Snapshot-only records retained and flagged.','meaning':'Snapshot comparison only; it does not establish real-world completeness, correctness, or currentness.'},
 'counts':{'feature_service_snapshot':len(A),'map_export_snapshot':len(B),'matched_in_both':len(set(byA)&set(byB)),'feature_service_only':len(missing),'map_export_only':len(maponly),'reconciled_union':len(reconciled),'matched_records_with_any_property_or_geometry_difference':len(shared_differences)},
 'shared_record_comparison':{'attributes_compared':'all property keys and values','geometry_compared':'exact parsed GeoJSON geometry objects','all_shared_equal':len(shared_differences)==0,'differences':shared_differences},
 'feature_service_only_records':missing_rows,
 'map_export_only_records':[{'ATS':ats,'web_id':byB[ats]['properties']['web_id'],'Name':byB[ats]['properties']['Name']} for ats in maponly],
 'observed_identifier_pattern':{'missing_web_id_numeric_suffixes':pattern,'all_are_divisible_by_9':all(i%9==0 for i in pattern),'interpretation':'Observed regularity only; no cause inferred.'},
 'identifier_checks':{'ATS_unique_in_service':len(byA)==len(A),'ATS_unique_in_map_export':len(byB)==len(B),'web_id_unique_in_service':len({f['properties']['web_id'] for f in A})==len(A),'web_id_unique_in_map_export':len({f['properties']['web_id'] for f in B})==len(B),'ATS_web_id_consistent_for_all_matches':all(byA[k]['properties']['web_id']==byB[k]['properties']['web_id'] for k in set(byA)&set(byB))},
 'duplicate_checks':{'service_Building_C_duplicate_groups':service_building_dups,'service_Building_C_duplicate_group_count':len(service_building_dups),'service_exact_coordinate_duplicate_groups':service_coord_dups,'service_exact_coordinate_duplicate_group_count':len(service_coord_dups),'map_export_Building_C_duplicate_group_count':len(map_building_dups),'note':'Building_C is not a unique school-record key; retain distinct ATS records. Exact-coordinate sharing is retained, not jittered or deduplicated.'},
 'coordinate_checks':{'geometry_types':dict(collections.Counter(f['geometry']['type'] for f in reconciled)),'property_longitude_latitude_match_geometry_within_1e-8_degrees':all(abs(f['properties']['Longitude']-f['geometry']['coordinates'][0])<1e-8 and abs(f['properties']['Latitude']-f['geometry']['coordinates'][1])<1e-8 for f in reconciled),'extent_lon_lat':[min(f['geometry']['coordinates'][0] for f in reconciled),min(f['geometry']['coordinates'][1] for f in reconciled),max(f['geometry']['coordinates'][0] for f in reconciled),max(f['geometry']['coordinates'][1] for f in reconciled)],'source_crs_metadata':'absent','measurement_caveat':'Display only; no CRS transformation or distance/area analysis performed.'},
 'unresolved':['Snapshot dates/update times are absent.','No independent authoritative school register or service metadata was supplied.','The cause of the 14 map-export omissions is unknown; the modulo-9 identifier pattern is not causal evidence.','No source documentation explains Geographic codes or feature lineage.']}
(W/'reconciliation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
# CSV crosswalk
import csv
with open(W/'school_snapshot_crosswalk.csv','w',newline='',encoding='utf-8') as out:
 fields=['ATS','web_id','Name','Building_C','Location_C','Geographic','Latitude','Longitude','in_feature_service_snapshot','in_map_export_snapshot','snapshot_reconciliation']
 wr=csv.DictWriter(out,fieldnames=fields);wr.writeheader()
 for f in reconciled:
  p=f['properties']; wr.writerow({k:p.get(k) for k in fields})
print(json.dumps(report['counts'],indent=2))
print('missing suffix pattern',pattern)
print('dups',len(service_building_dups),len(service_coord_dups),'coords ok',report['coordinate_checks']['property_longitude_latitude_match_geometry_within_1e-8_degrees'])