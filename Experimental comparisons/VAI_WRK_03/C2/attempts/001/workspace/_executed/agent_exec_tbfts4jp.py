import os,subprocess,sys,pandas as pd,json
w=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr)
# independent output checks
x=pd.read_csv(w+'/capacity_account.csv'); fac=x[x.record_type=='FACILITY']; s=x[x.record_type=='CENTRE_ESTIMATE'].iloc[0]
print('rows',len(fac), 'ids unique',fac.hospital_id.is_unique, 'target rows',len(fac[fac.included_open_in_centre]),'target beds',fac.loc[fac.included_open_in_centre,'beds_recorded'].sum(),'discrepancies',fac.assignment_discrepancy.sum(),'PA open missing',((fac.status=='OPEN')&(fac.beds_recorded.isna())).sum())
print('manual rate',438/159805*1000,'summary',s.centre_known_open_beds_per_1000,'note words',len(open(w+'/decision_note.md').read().split()))
print('files',[(n,os.path.getsize(w+'/'+n)) for n in ['capacity_account.csv','decision_note.md','analysis.py']])