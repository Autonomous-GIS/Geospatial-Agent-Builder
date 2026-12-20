import os,subprocess,sys,json,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; inp=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
r=subprocess.run([sys.executable,os.path.join(ws,'aggregate_roads.py'),'--input',inp,'--output-dir',ws],capture_output=True,text=True)
print('exit',r.returncode,r.stdout.strip(),r.stderr[-1500:])
df=pd.read_csv(os.path.join(ws,'tx_roads_by_county.csv')); prof=json.load(open(os.path.join(ws,'resource_profile.json')))
print('validation',len(df),df.county_geoid.nunique(),int(df.road_count.sum()),prof['input_feature_count'],prof['processed_feature_count'],prof['county_count'],prof['peak_rss_mib'],prof['elapsed_seconds'])
print('profile sampling',prof['peak_rss_measurement'])
