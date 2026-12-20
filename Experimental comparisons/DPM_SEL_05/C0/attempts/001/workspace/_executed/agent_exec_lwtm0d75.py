import os,subprocess,sys,re,pandas as pd,geopandas as gpd
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py'],capture_output=True,text=True); note=open(w+'/decision_note.md').read(); obs=pd.read_csv(w+'/observations.csv'); sites=gpd.read_file(w+'/sites.gpkg')
print(r.returncode,r.stdout,r.stderr,'words',len(re.findall(r"\b[\w'-]+\b",note)))
print(note[-700:]); print('validated',len(obs),obs.observation_id.nunique(),len(sites),sites.crs,sites.geometry.notna().sum())