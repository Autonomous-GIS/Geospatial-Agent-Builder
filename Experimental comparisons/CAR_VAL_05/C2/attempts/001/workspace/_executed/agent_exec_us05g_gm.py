import subprocess,os,pathlib,sys,pandas as pd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout[:1800]);print(r.stderr[:500])
# check artifact schema/stats and note word count not made yet
out=pd.read_csv(ws/'map_data.csv')
print('table',out.shape, 'unique site keys',out[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'coordinates',out[['latitude','longitude']].drop_duplicates().shape[0], 'county match',out.county_match.sum(), 'nonmissing means',out.pm25_2024_mean.notna().sum())
