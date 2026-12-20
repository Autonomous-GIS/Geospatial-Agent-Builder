import os,pathlib,pandas as pd
from PIL import Image
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); m=pd.read_csv(ws/'map_data.csv')
assert len(m)==50 and m[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]==50
assert m[['latitude','longitude']].drop_duplicates().shape[0]==50 and m.county_match.all()
assert m.pm25_2024_mean.notna().all() and m.valid_site_days.max()<=366
note=(ws/'decision_note.md').read_text()
print('note words',len(note.split()),'map size px',Image.open(ws/'map.png').size)
print('artifacts',[(n,(ws/n).is_file(),(ws/n).stat().st_size) for n in ['map.png','map_data.csv','decision_note.md','analysis.py']])
print('CSV cols',list(m.columns))
print('CSV summary means/day support',m.pm25_2024_mean.min(),m.pm25_2024_mean.max(),m.valid_site_days.min(),m.valid_site_days.median(),m.valid_site_days.max())
