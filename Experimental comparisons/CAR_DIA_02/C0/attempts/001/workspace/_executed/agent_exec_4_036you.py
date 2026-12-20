from pathlib import Path
from PIL import Image
import pandas as pd, os
W=Path(os.environ['AGENT_WORKSPACE'])
for name in ['coconino_road_map.png','tract_road_values.csv','map_review.md']:
 p=W/name; print(name,p.exists(),p.stat().st_size)
im=Image.open(W/'coconino_road_map.png'); print('png',im.format,im.size,im.mode)
d=pd.read_csv(W/'tract_road_values.csv',dtype={'tract_geoid':str}); print('rows',len(d),'unique GEOIDs',d.tract_geoid.nunique(),'nulls',int(d.isna().sum().sum()),'density class counts',d.density_quintile.value_counts().sort_index().to_dict(),'total class counts',d.total_length_quintile.value_counts().sort_index().to_dict(),'nonpositive',int((d.road_length_km<=0).sum()))
print('review size/chars',len((W/'map_review.md').read_text()))
