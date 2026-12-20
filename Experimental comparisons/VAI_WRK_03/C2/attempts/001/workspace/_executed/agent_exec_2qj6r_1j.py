import os,subprocess,sys,pandas as pd,json, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True); print('rerun',r.returncode,r.stdout.strip(),r.stderr.strip())
note=(w/'decision_note.md').read_text(); df=pd.read_csv(w/'capacity_account.csv'); fac=df[df.record_type=='FACILITY']; sm=df[df.record_type=='CENTRE_ESTIMATE'].iloc[0]
print('note_words',len(note.split()),'summary_count',len(df[df.record_type=='CENTRE_ESTIMATE']))
print('facility rows',len(fac),'unique ids',fac.hospital_id.is_unique,'centre target rows',len(fac[fac.included_open_in_centre]),'centre included sum',fac.beds_contribution_to_centre.sum(),'missing open beds PA',((fac.status=='OPEN')&fac.beds_recorded.isna()).sum(),'mismatches',int(fac.assignment_discrepancy.sum()))
print('computed summary',sm[['centre_population_2024','centre_open_facility_count','centre_open_known_capacity_count','centre_open_missing_capacity_count','centre_known_open_beds','centre_known_open_beds_per_1000']].to_dict())
print('manual',438/159805*1000,'files',[(x.name,x.stat().st_size) for x in [w/'capacity_account.csv',w/'decision_note.md',w/'analysis.py']])
