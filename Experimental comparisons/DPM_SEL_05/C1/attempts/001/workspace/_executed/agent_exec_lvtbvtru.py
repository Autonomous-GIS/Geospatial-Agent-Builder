import os, pathlib, subprocess, pandas as pd, geopandas as gpd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout.strip(),r.stderr.strip()[:300])
o=pd.read_csv(w/'observations.csv'); s=gpd.read_file(w/'sites.gpkg')
print('final',len(o),len(s),o.observation_id.nunique(),s.site_id.nunique(),o.comparison_usable.sum(),o.loc[o.comparison_usable,'county_for_comparison'].nunique(),s.crs)
print('files',[(n,(w/n).stat().st_size) for n in ['sites.gpkg','observations.csv','decision_note.md','analysis.py']])
