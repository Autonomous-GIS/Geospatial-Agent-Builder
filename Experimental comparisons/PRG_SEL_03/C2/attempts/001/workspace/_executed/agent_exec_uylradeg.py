import os,pathlib,subprocess,sys,pandas as pd,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
need=['analysis.py','results.csv','decision_note.md']
print('files', {n:(W/n).exists() for n in need})
note=(W/'decision_note.md').read_text(); print('note_words',len(note.split()))
cp=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print('rerun_exit',cp.returncode,'stderr',cp.stderr[:500]); print('summary',cp.stdout[:1200])
df=pd.read_csv(W/'results.csv',dtype={'LINEARID':'string','state_code':'string','county_geoid':'string'})
print('csv_rows',len(df),'cols',list(df.columns),'uniqueIDs',df.LINEARID.nunique(),'lengthsumkm',df.within_county_length_km.sum(),'invalid lengths',int((~df.within_county_length_m.map(lambda x: pd.notna(x) and x>=0)).sum()))
print('codes',df.county_geoid.value_counts().to_dict())
