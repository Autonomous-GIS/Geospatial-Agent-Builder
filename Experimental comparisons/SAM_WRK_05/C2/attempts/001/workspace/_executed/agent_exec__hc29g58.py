import os,subprocess,sys,geopandas as gpd,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']);r=subprocess.run([sys.executable,str(w/'analysis.py')],capture_output=True,text=True)
print('exit',r.returncode);print(r.stdout[:1500]);print(r.stderr)
x=gpd.read_file(w/'clusters.gpkg'); s=pd.read_csv(w/'cluster_summary.csv');print('features',len(x),'clusters',x.cluster_id.value_counts().to_dict(),'crs',x.crs,'geom valid',x.geometry.is_valid.all(),'types',x.nearest_hospital_type.value_counts().to_dict());print(s[['cluster_id','estimated_total_population','estimated_below_poverty','poverty_rate_weighted','nearest_hospital_types']].to_string(index=False))
