from pathlib import Path
import os,geopandas as gpd,pandas as pd,json
w=Path(os.environ['AGENT_WORKSPACE'])
for f in ['clusters.gpkg','cluster_summary.csv','decision_note.md','analysis.py']:
 p=w/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
print('note words',len((w/'decision_note.md').read_text().split()))
g=gpd.read_file(w/'clusters.gpkg');s=pd.read_csv(w/'cluster_summary.csv')
print('features',len(g),'summary rows',len(s),'geoms_valid',g.geometry.is_valid.all(),'unique GEOID',g.GEOID.is_unique,'population totals consistent',g.total_population_est.sum()==s.estimated_total_population.sum())