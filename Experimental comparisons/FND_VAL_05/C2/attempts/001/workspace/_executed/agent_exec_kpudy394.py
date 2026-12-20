import pandas as pd, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(ws/'results.csv')
print(d[d.nearest_open_wa_distance_km>=20][['GEOID','tract_name','population_est','nearest_open_wa_distance_km','nearest_open_wa_hospital_county']].to_string(index=False))
note=(ws/'decision_note.md').read_text(); print('word count',len(note.split())); print(note)
print('CSV',d.shape,'nulls',d.isna().sum().to_dict(),'distance bounds',d.nearest_open_wa_distance_km.min(),d.nearest_open_wa_distance_km.max())
