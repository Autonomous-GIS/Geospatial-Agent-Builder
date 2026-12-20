import pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(p,'facility_snapshot_a.csv'),dtype=str,keep_default_na=False)
b=pd.read_csv(os.path.join(p,'facility_snapshot_b.csv'),dtype=str,keep_default_na=False)
A=a.set_index('uid',drop=False); B=b.set_index('uid',drop=False)
common=sorted(set(A.index)&set(B.index)); onlyA=sorted(set(A.index)-set(B.index)); onlyB=sorted(set(B.index)-set(A.index))
# A->B mapping; compare all fields except UID
mapping={c:c for c in a.columns if c in b.columns}; mapping['facname']='facility_name'
changed=[]
for uid in common:
 for ac,bc in mapping.items():
  if ac=='uid': continue
  av=A.at[uid,ac]; bv=B.at[uid,bc]
  if av!=bv: changed.append({'uid':uid,'field_A':ac,'value_A':av,'field_B':bc,'value_B':bv})
summary_fields=[]
for ac,bc in mapping.items():
 n=sum(A.at[uid,ac]!=B.at[uid,bc] for uid in common)
 summary_fields.append({'field_A':ac,'field_B':bc,'compared_records':len(common),'differences':n})
field=pd.DataFrame(summary_fields)
changes=pd.DataFrame(changed,columns=['uid','field_A','value_A','field_B','value_B'])
field.to_csv(os.path.join(w,'field_change_summary.csv'),index=False)
changes.to_csv(os.path.join(w,'matched_record_field_differences.csv'),index=False)
pd.DataFrame({'uid':onlyA}).to_csv(os.path.join(w,'records_only_in_A.csv'),index=False)
pd.DataFrame({'uid':onlyB}).to_csv(os.path.join(w,'records_only_in_B.csv'),index=False)
print('shapes',a.shape,b.shape,'unique uid',A.uid.is_unique,B.uid.is_unique,'nonblank',A.uid.ne('').all(),B.uid.ne('').all())
print('boro counts',a.boro.value_counts().to_dict(),b.boro.value_counts().to_dict())
print('records',len(common),len(onlyA),len(onlyB),'field diffs',len(changed))
print('schema A only',sorted(set(a.columns)-set(b.columns)),'B only',sorted(set(b.columns)-set(a.columns)))
print('nonzero changes fields',field[field.differences>0].to_dict('records'))
print('all matched same post map',not changed)
# geometry separately included in field mapping; field count and category summary maybe group count for A-only & B common
print('A groups top',a.facgroup.value_counts().head(8).to_dict())
# write summary and state
s={'input_files':{'A':'facility_snapshot_a.csv','B':'facility_snapshot_b.csv'},'rows':{'A':len(a),'B':len(b)},'geographic_scope':{'A':a.boro.value_counts().to_dict(),'B':b.boro.value_counts().to_dict()},'key':{'field':'uid','A_unique_nonblank':bool(A.uid.is_unique and A.uid.ne('').all()),'B_unique_nonblank':bool(B.uid.is_unique and B.uid.ne('').all())},'record_comparison':{'same_uid':len(common),'only_A':len(onlyA),'only_B':len(onlyB),'matched_records_with_any_value_difference':len(set(x['uid'] for x in changed))},'schema':{'same_number_of_fields':len(a.columns)==len(b.columns),'A_only_fields':sorted(set(a.columns)-set(b.columns)),'B_only_fields':sorted(set(b.columns)-set(a.columns)),'semantic_name_mapping':'A.facname corresponds exactly to B.facility_name for all shared UIDs'},'matched_attribute_differences':len(changed),'interpretation':'B is a strict UID-based subset of A; all matched fields are identical after normalizing the facility-name field rename. Snapshot chronology is not established by the filenames.','artifacts':['comparison_summary.json','field_change_summary.csv','matched_record_field_differences.csv','records_only_in_A.csv','records_only_in_B.csv']}
json.dump(s,open(os.path.join(w,'comparison_summary.json'),'w'),indent=2)
sp=os.path.join(w,'skill_task_state.json')
st=json.load(open(sp)); st['evidence']=['A: 10,030 rows; B: 1,433 rows; all rows Brooklyn (boro=BROOKLYN, borocode=3).','UID is nonblank and unique in both; 1,433 shared UIDs, 8,597 A-only, 0 B-only.','Both schemas have 38 columns; only column-name difference is facname in A vs facility_name in B.','All shared UID records match exactly across fields after the name-field mapping, including geometry.','Created auditable comparison outputs in Workspace.']; st['completed_operations'] += ['Validated schema and full-coverage/UID counts','Compared each field value for all shared UIDs including geometry','Exported A-only/B-only UID lists and comparison summaries']; st['unresolved_assumptions']=['The files provide no acquisition dates/version metadata; direction of change (which is newer) cannot be determined.','UID is treated as stable record identity; uniqueness and exact overlap support the comparison, but field definition/lineage is not supplied.']; st['validation_gates']=['Confirmed equal Brooklyn scope','Confirmed unique nonblank UID in each input','Compared every field on matched UID rows after one field rename normalization','Checked geometry as an exact string field comparison; no differences on matched records']; st['next_action']='Report counts, schema rename, no changes in matched records, and the subset limitation with artifact paths.'; json.dump(st,open(sp,'w'),indent=2)
