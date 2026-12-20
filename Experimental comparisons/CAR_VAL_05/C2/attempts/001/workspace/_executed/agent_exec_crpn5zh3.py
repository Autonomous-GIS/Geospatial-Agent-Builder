import subprocess,os,pathlib,sys,pandas as pd,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('analysis exit',r.returncode); print(r.stdout[:1300]); print('warnings',r.stderr.strip()[:400])
assert r.returncode==0
m=pd.read_csv(ws/'map_data.csv')
assert len(m)==50 and m[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]==50
assert m[['latitude','longitude']].drop_duplicates().shape[0]==50
assert m.county_match.all() and m.pm25_2024_mean.notna().all()
assert (m.pm25_2024_mean.min()>=0) and (m.valid_site_days.max()<=366)
note=(ws/'decision_note.md').read_text(); print('note words',len(note.split()),'map dims/bytes',__import__('PIL').Image.open(ws/'map.png').size, (ws/'map.png').stat().st_size)
print('all requested',[(n,(ws/n).is_file(),(ws/n).stat().st_size if (ws/n).exists() else None) for n in ['map.png','map_data.csv','decision_note.md','analysis.py']])
