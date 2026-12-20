import os,subprocess,sys,pandas as pd,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True,timeout=120)
print(r.returncode,r.stdout,r.stderr[:1000])
df=pd.read_csv(w/'tract_reconciliation.csv'); note=(w/'decision_note.md').read_text()
print('CSV',df.shape,'sum adj vs county',df.developed_area_reconciled_km2.sum(),df.county_direct_developed_km2.iloc[0], 'raw pct range',df.developed_pct_of_valid_land_raw.min(),df.developed_pct_of_valid_land_raw.max())
print('note words',len(note.split()),'cols',list(df.columns));print(note)
