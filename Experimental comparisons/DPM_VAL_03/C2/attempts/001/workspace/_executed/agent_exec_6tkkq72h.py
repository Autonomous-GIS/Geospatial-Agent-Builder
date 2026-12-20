import runpy,os,pandas as pd, geopandas as gpd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
r=pd.read_csv(ws/'validation.csv'); g=gpd.read_file(ws/'validated_facilities.gpkg',layer='validated_facilities'); note=(ws/'decision_note.md').read_text()
print('failures',r.loc[r.status=='fail','check'].tolist(),'warnings',r.loc[r.status=='warning',['check','count']].to_dict('records'))
print('count/crs',len(g),g.crs,'note_words',len(note.split()),'crs_assumption_stated','does not declare a CRS' in note)
