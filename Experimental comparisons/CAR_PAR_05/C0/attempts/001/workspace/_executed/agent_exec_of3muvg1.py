import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; s=p.read_text().replace('joined to 2020-style tract geometries by GEOID','joined to the supplied census-tract geometries by GEOID'); p.write_text(s)
# lightweight artifact validation
import pandas as pd
x=pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'map_data.csv');print('rows',len(x),'unique GEOIDs',x.GEOID.nunique(),'unavailable',x.poverty_rate_pct.isna().sum(),'note words',len(s.split()));print('required present',all((pathlib.Path(os.environ['AGENT_WORKSPACE'])/f).is_file() for f in ['map_a.png','map_b.png','map_data.csv','decision_note.md','analysis.py']))