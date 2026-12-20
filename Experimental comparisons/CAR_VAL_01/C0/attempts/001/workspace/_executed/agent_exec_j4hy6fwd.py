from pathlib import Path
import pandas as pd
from PIL import Image
import json
out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(out/'king_landcover_areas.csv')
im=Image.open(out/'king_landcover_map.png')
print('png',im.format, im.size, im.mode)
print('csv rows',len(df),'classrows',len(df[df.class_code!='TOTAL']),'total row',df.iloc[-1].to_dict())
print('class area sum',df.iloc[:-1].area_sq_mi.sum(),'total',df.iloc[-1].area_sq_mi)
print('pct sum',df.iloc[:-1].pct_county_pixels.sum())
print((out/'map_check.md').read_text()[:2200])