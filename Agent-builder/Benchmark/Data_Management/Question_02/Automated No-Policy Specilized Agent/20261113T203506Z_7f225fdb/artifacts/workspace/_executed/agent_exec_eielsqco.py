import pandas as pd, os, json, numpy as np
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(p,'facility_snapshot_a.csv'),dtype=str,keep_default_na=False).set_index('uid',drop=False)
b=pd.read_csv(os.path.join(p,'facility_snapshot_b.csv'),dtype=str,keep_default_na=False).set_index('uid',drop=False)
mapb={c:c for c in b.columns}; mapb['facility_name']='facname'
compare=[c for c in a.columns if c in mapb.values() and c!='uid']
# mapping A field to B corresponding field
corr={c: ('facility_name' if c=='facname' else c) for c in compare}
common=sorted(set(a.index)&set(b.index))
fieldrows=[]; diffs=[]
for col in compare:
 bc=corr[col]
 changed=[]
 for uid in common:
  av=a.at[uid,col]; bv=b.at[uid,bc]
  if av != bv: changed.append((uid,av,bv))
 fieldrows.append({'field_A':col,'field_B':bc,'matched_records':len(common),'exact_value_differences':len(changed)})
 for uid,av,bv in changed:
  diffs.append({'uid':uid,'field_A':col,'value_A':av,'field_B':bc,'value_B':bv})
fs=pd.DataFrame(fieldrows).sort_values('exact_value_differences',ascending=False)
df=pd.DataFrame(diffs)
print('common fields',len(compare),'changed fields',fs[fs.exact_value_differences>0].to_dict('records'))
print('Total field comparisons mismatches',len(df),'rows with any',df.uid.nunique())
print(df.head(35).to_string(index=False))
# equality per matched row
print('rows exact equivalent (post mapping)',len(common)-df.uid.nunique())
# geometry differs? compute xy deltas and coordinates
if 'geometry' in a:
 ga=a.loc[common,'geometry']; gb=b.loc[common,'geometry']
 print('geometry differences',int((ga!=gb).sum()),'same',int((ga==gb).sum()))
# formulate broad comparisons for numeric coordinate distances latlon; bounds
for c in ['latitude','longitude','xcoord','ycoord']:
 x=pd.to_numeric(a.loc[common,c],errors='coerce'); y=pd.to_numeric(b.loc[common,c],errors='coerce')
 d=(x-y).abs()
 print(c,'diff count',int((d>0).sum()),'max',d.max(),'median',d.median())
print('first/last sorted uid examples')
print('A-only',sorted(set(a.index)-set(b.index))[:8])
# report artifacts
fs.to_csv(os.path.join(w,'field_change_summary.csv'),index=False)
df.to_csv(os.path.join(w,'matched_record_field_differences.csv'),index=False)
summary={'A_rows':len(a),'B_rows':len(b),'A_brooklyn':int((a.boro=='BROOKLYN').sum()),'B_brooklyn':int((b.boro=='BROOKLYN').sum()),'A_uid_unique':bool(a.uid.is_unique),'B_uid_unique':bool(b.uid.is_unique),'matched_uid_count':len(common),'A_only_uid_count':len(set(a.index)-set(b.index)),'B_only_uid_count':len(set(b.index)-set(a.index)),'field_mapping':{'facname':'facility_name'},'field_differences_total':len(df),'matched_rows_with_any_field_difference':int(df.uid.nunique()),'exactly_equal_matched_rows_after_mapping':len(common)-df.uid.nunique(),'field_changes':fs[fs.exact_value_differences>0].to_dict('records'),'artifacts':['field_change_summary.csv','matched_record_field_differences.csv']}
with open(os.path.join(w,'comparison_summary.json'),'w') as f: json.dump(summary,f,indent=2)
# update state
statep=os.path.join(w,'skill_task_state.json'); state=json.load(open(statep)); state['evidence']=['A and B CSVs: all records report boro=BROOKLYN, borocode=3; uid is nonblank and unique in each.','B UID set is fully contained in A UID set.','Normalized comparison maps A.facname to B.facility_name.','Detailed outputs: field_change_summary.csv, matched_record_field_differences.csv, comparison_summary.json.']; state['completed_operations'] += ['Verified both snapshots contain Brooklyn only and UID is unique/nonblank','Compared all shared UIDs, mapping facname to facility_name','Created field-level summary and matched-record differences artifacts']; state['next_action']='Inspect field and geometry differences, assess comparability and prepare concise results.'; json.dump(state,open(statep,'w'),indent=2)
