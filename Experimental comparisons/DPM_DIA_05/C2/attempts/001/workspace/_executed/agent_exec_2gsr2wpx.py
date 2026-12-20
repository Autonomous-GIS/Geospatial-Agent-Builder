from pathlib import Path
import os, geopandas as gpd,pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); print((W/'decision_note.md').read_text()); print('wordcount',len((W/'decision_note.md').read_text().split()))
a=pd.read_csv(W/'audit.csv'); out=gpd.read_file(W/'roads_reviewed.gpkg',layer='roads_reviewed')
print('length_m sum',a.length_m.sum(),'length_ft',a.length_ft_2926.sum(),'relation',a.county_relation.value_counts().to_dict(),'rows',len(a),len(out))
print('exact conversion',abs(a.length_m.sum()-a.length_ft_2926.sum()*(1200/3937)))