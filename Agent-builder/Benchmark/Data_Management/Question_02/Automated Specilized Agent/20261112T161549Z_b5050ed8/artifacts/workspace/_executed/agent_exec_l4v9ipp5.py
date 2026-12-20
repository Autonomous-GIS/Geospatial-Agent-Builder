import os, json, hashlib, pandas as pd, numpy as np
from pathlib import Path
src=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
fa='facility_snapshot_a.csv'; fb='facility_snapshot_b.csv'; pa=src/fa; pb=src/fb
# Read as strings and retain empty cells as empty strings. Avoid type inference that could damage IDs/leading zeros.
a=pd.read_csv(pa,dtype=str,keep_default_na=False); b=pd.read_csv(pb,dtype=str,keep_default_na=False)
cols_a=list(a.columns); cols_b=list(b.columns)
# Map one field-name difference; all other column names must match.
assert len(cols_a)==len(cols_b)==38
assert set(cols_a)-{'facname'} == set(cols_b)-{'facility_name'}
assert 'facname' in cols_a and 'facility_name' in cols_b
assert a.uid.is_unique and b.uid.is_unique and (a.uid!='').all() and (b.uid!='').all()
A=a.set_index('uid',drop=False); B=b.set_index('uid',drop=False)
ids_a=set(A.index); ids_b=set(B.index); common=ids_a&ids_b; only_a=ids_a-ids_b; only_b=ids_b-ids_a
# Compare all values on matching IDs, applying only the explicitly justified header alias.
field_rows=[]; changed_by_field={}; changed_rows=[]
for cb in cols_b:
 ca='facname' if cb=='facility_name' else cb
 mismatches=[]
 for uid in common:
  if A.at[uid,ca] != B.at[uid,cb]: mismatches.append(uid)
 field_rows.append({'field_snapshot_a':ca,'field_snapshot_b':cb,'common_ids_compared':len(common),'mismatching_common_records':len(mismatches),'status':'renamed header only' if ca!=cb else ('identical values' if not mismatches else 'values differ')})
 if mismatches: changed_by_field[cb]=len(mismatches)
for uid in common:
 diff=[]
 for cb in cols_b:
  ca='facname' if cb=='facility_name' else cb
  if A.at[uid,ca] != B.at[uid,cb]: diff.append(cb)
 if diff: changed_rows.append({'uid':uid,'changed_fields':';'.join(diff)})
assert len(common)==1433 and len(only_a)==8597 and len(only_b)==0
assert not changed_by_field and not changed_rows
# Brooklyn coverage validation
geo_check={}
for label,df in [('A',a),('B',b)]:
 geo_check[label]={'boro_values':sorted(df.boro.unique().tolist()),'borocode_values':sorted(df.borocode.unique().tolist()),'city_values':sorted(df.city.unique().tolist())}
# Status per A source record, including B-only if ever present (not applicable here).
map_b={u:i+1 for i,u in enumerate(b.uid)}
status=[]
for i,row in a.iterrows():
 uid=row.uid
 status.append({'uid':uid,'comparison_status':'present_in_both_identical_after_header_alias' if uid in common else 'only_in_snapshot_a','a_csv_data_row':i+1,'b_csv_data_row':map_b.get(uid,''),'changed_fields':''})
for j,row in b.iterrows():
 if row.uid not in ids_a:
  status.append({'uid':row.uid,'comparison_status':'only_in_snapshot_b','a_csv_data_row':'','b_csv_data_row':j+1,'changed_fields':''})
# outputs
pd.DataFrame(field_rows).to_csv(out/'brooklyn_facility_field_comparison.csv',index=False)
pd.DataFrame(status).to_csv(out/'brooklyn_facility_record_status.csv',index=False)
a[a.uid.isin(only_a)].to_csv(out/'brooklyn_facilities_only_in_snapshot_a.csv',index=False)
# Category counts distinguish presence status; not an inference about reason for omission.
cat=a[['uid','facgroup']].copy(); cat['comparison_status']=cat.uid.map(lambda x:'only_in_snapshot_a' if x in only_a else 'present_in_both')
cat_summary=cat.groupby(['facgroup','comparison_status'],dropna=False).size().unstack(fill_value=0).reset_index()
cat_summary.to_csv(out/'brooklyn_facility_counts_by_group.csv',index=False)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
 return h.hexdigest()
summary={
 'comparison':'facility_snapshot_a.csv versus facility_snapshot_b.csv',
 'comparison_basis':'uid exact match; string-for-string attributes; one explicit header alias facname (A) = facility_name (B)',
 'source_files':[
  {'name':fa,'bytes':pa.stat().st_size,'sha256':sha(pa),'rows':len(a),'columns':len(cols_a)},
  {'name':fb,'bytes':pb.stat().st_size,'sha256':sha(pb),'rows':len(b),'columns':len(cols_b)}],
 'results':{'unique_uid_a':len(ids_a),'unique_uid_b':len(ids_b),'matched_uid_count':len(common),'only_in_a_count':len(only_a),'only_in_b_count':len(only_b),'matched_records_with_attribute_value_differences':len(changed_rows),'identical_matched_records_after_header_alias':len(common),'columns_a_only':['facname'],'columns_b_only':['facility_name'],'other_schema_difference_count':0},
 'validation':{'uids_unique_nonblank_in_both':True,'all_b_ids_exist_in_a':len(only_b)==0,'matched_attributes_equal_after_alias':len(changed_rows)==0,'borough_coverage':geo_check,'comparison_treatment':'CSV fields read as strings; empty fields retained as empty strings; no trimming, type casting, fuzzy matching, spatial matching, or normalization.'},
 'limitations':['Source files do not state their dates, release/version identifiers, extraction filters, or intended update relationship; A-only records therefore mean absent from B, not proven deletions over time.','The comparison establishes row/field equality, not source completeness, facility identity beyond uid, CRS correctness, positional accuracy, or fitness for a particular use.']
}
(out/'brooklyn_facility_comparison_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
report=f'''# Brooklyn facilities inventory comparison

## Result

| Measure | Snapshot A | Snapshot B / comparison |
|---|---:|---:|
| Records | {len(a):,} | {len(b):,} |
| Unique `uid` values | {len(ids_a):,} | {len(ids_b):,} |
| `uid` present in both | — | {len(common):,} |
| Present only in A | — | {len(only_a):,} |
| Present only in B | — | {len(only_b):,} |
| Shared records with changed attribute values | — | {len(changed_rows):,} |

**Interpretation:** B is an exact `uid` subset of A: all {len(b):,} B records match A on every shared attribute value. The sole schema difference is a field rename, `facname` (A) to `facility_name` (B). A has {len(only_a):,} records not found in B; B adds no records. Since there are no dates or version metadata, this is a set difference, not proof that those A-only records were deleted later or that B is a filtered release.

Both files contain only `BROOKLYN` in `boro`/`city` and `3` in `borocode`.

## Method and verification

- Read both CSVs with values retained as strings and empty cells represented as empty strings, preserving IDs, leading zeros, and source spellings.
- Matched on exact, unique, nonblank `uid`; no names, approximate geometry, or spatial proximity were used to infer identity.
- Compared all {len(cols_b):,} aligned fields for all {len(common):,} matched IDs; mapped only `facname` ↔ `facility_name`. No trimming, casting, normalization, or other field aliases were applied.
- Verified unique keys, subset relation, and zero mismatches on shared records. Source SHA-256 values and byte sizes are in the JSON summary.

## Artifacts

- `brooklyn_facility_comparison_summary.json` — counts, hashes, comparison rules, validation and limitations.
- `brooklyn_facility_record_status.csv` — one status row per source record, with source CSV data-row positions.
- `brooklyn_facilities_only_in_snapshot_a.csv` — full source-A rows absent from B, preserving A's original schema.
- `brooklyn_facility_field_comparison.csv` — per-field comparison of shared records.
- `brooklyn_facility_counts_by_group.csv` — record counts by `facgroup` and presence status.

## Limits

The supplied files do not identify capture dates, release numbers, source authority, or extraction/filter criteria. Therefore no temporal direction or reason for the 8,597-record difference can be established. This is a tabular/key-and-attribute comparison; it does not validate facility truth/completeness, spatial reference metadata, coordinate accuracy, or geometry correctness.
'''
(out/'brooklyn_facility_comparison_report.md').write_text(report,encoding='utf-8')
# Compact inspectable task state per specialist workflow.
state={'objective':'Compare two supplied Brooklyn facilities inventory CSVs and describe record/schema changes with auditable outputs.','definitions':{'identity_key':'uid (exact match; unique/nonblank in both)','comparison_scope':'all CSV fields and records; exact string values, with only facname (A) mapped to facility_name (B)','geographic_scope':'validated boro/city = BROOKLYN and borocode = 3 in both inputs'},'selected_method':'Schema and key inventory; exact UID joins; field-by-field string comparison; one explicit field-name alias; report one-sided records without inferring chronology.','inputs':[{'path':str(pa),'bytes':pa.stat().st_size,'sha256':sha(pa),'rows':len(a),'columns':len(cols_a),'date/version':'not supplied'},{'path':str(pb),'bytes':pb.stat().st_size,'sha256':sha(pb),'rows':len(b),'columns':len(cols_b),'date/version':'not supplied'}],'verified_evidence_and_artifacts':[str(out/n) for n in ['brooklyn_facility_comparison_report.md','brooklyn_facility_comparison_summary.json','brooklyn_facility_record_status.csv','brooklyn_facilities_only_in_snapshot_a.csv','brooklyn_facility_field_comparison.csv','brooklyn_facility_counts_by_group.csv']],'completed_operations':['Read CSVs as strings without NA/type inference.','Verified unique, nonblank UID keys and Brooklyn coverage.','Matched 1,433 UIDs; determined all B keys are present in A.','Compared all shared records after the one header alias; zero attribute differences.','Exported A-only records, full key status, field comparison, category counts, hashes and report.'],'results':summary['results'],'unresolved_assumptions':['The labels A/B do not establish temporal order.','Reason for the membership subset is unknown; source dates and filters are absent.','No CRS/accuracy/completeness validation performed.'],'validation_gates':{'unique_identifiers':'pass','schema_alignment_documented':'pass','matched_attribute_equality':'pass','source_hashes_recorded':'pass','chronology_reason_for_difference':'unresolved and explicitly not inferred'},'next_action':'Deliver summary and artifacts; if the user needs temporal change attribution, obtain source dates/release notes or filter criteria.'}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'workspace':str(out),'artifacts':[p.name for p in out.glob('brooklyn_facility_*')]+['skill_task_state.json'],'results':summary['results'],'hashes':[x['sha256'] for x in summary['source_files']]},indent=2))