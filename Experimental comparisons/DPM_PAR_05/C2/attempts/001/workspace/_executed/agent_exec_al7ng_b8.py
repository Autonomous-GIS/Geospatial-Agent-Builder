import os,pathlib,runpy,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); runpy.run_path(str(w/'analysis.py'),run_name='__main__')
a=pd.read_csv(w/'audit.csv')
print(a[a.audit_type=='scenario'][['scenario','record_count','candidate_facility_count','location_group_count','records_with_known_beds','original_unknown_records','remaining_unknown_records','unknown_share','known_beds_sum','max_one_record_per_group_beds']].to_string(index=False))
print(a[a.audit_type=='near_location_pair'][['record_id_a','record_id_b','hospital_id_a','hospital_id_b','name_a','name_b','distance_m','beds_a','beds_b']].to_string(index=False))